import json
import logging
import os
import time
import unittest
import urllib.error
import urllib.request
from itertools import count


BASE_URL = os.getenv("PETSTORE_BASE_URL", "https://petstore.swagger.io/v2")
_ID_COUNTER = count(int(time.time() * 1000))

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(message)s",
)
LOGGER = logging.getLogger(__name__)


class PetApiTests(unittest.TestCase):
    def request_json(
        self,
        method,
        path,
        payload=None,
        raw_body=None,
        expected_status=200,
        headers=None,
    ):
        request_headers = {"Accept": "application/json"}
        if headers:
            request_headers.update(headers)

        data = None
        if payload is not None:
            request_headers.setdefault("Content-Type", "application/json")
            data = json.dumps(payload).encode("utf-8")
        elif raw_body is not None:
            data = raw_body

        request = urllib.request.Request(
            f"{BASE_URL}{path}",
            data=data,
            headers=request_headers,
            method=method,
        )
        request_url = f"{BASE_URL}{path}"
        request_body = None
        if data is not None:
            request_body = data.decode("utf-8", errors="replace")

        LOGGER.info(
            "Request method=%s url=%s headers=%s body=%s",
            method,
            request_url,
            request_headers,
            request_body,
        )

        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                status = response.status
                body = response.read().decode("utf-8")
        except urllib.error.HTTPError as error:
            status = error.code
            body = error.read().decode("utf-8")

        LOGGER.info(
            "Response method=%s url=%s status=%s body=%s",
            method,
            request_url,
            status,
            body,
        )

        self.assertEqual(
            status,
            expected_status,
            msg=f"{method} {path} returned {status} with body: {body}",
        )

        if not body.strip():
            return None

        return json.loads(body)

    def make_pet_payload(self, *, name="codex-pet", status="available"):
        pet_id = next(_ID_COUNTER)
        return {
            "id": pet_id,
            "category": {"id": 1, "name": "test-category"},
            "name": name,
            "photoUrls": ["https://example.com/pet.png"],
            "tags": [{"id": 1, "name": "automation"}],
            "status": status,
        }

    def create_pet(self, *, name="codex-pet", status="available"):
        payload = self.make_pet_payload(name=name, status=status)
        response = self.request_json("POST", "/pet", payload=payload, expected_status=200)
        self.assertEqual(response["id"], payload["id"])
        self.addCleanup(self.delete_pet_if_present, payload["id"])
        return payload

    def delete_pet_if_present(self, pet_id):
        request = urllib.request.Request(
            f"{BASE_URL}/pet/{pet_id}",
            method="DELETE",
            headers={"Accept": "application/json"},
        )
        LOGGER.info("Cleanup delete request url=%s/pet/%s", BASE_URL, pet_id)

        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                LOGGER.info(
                    "Cleanup delete response url=%s/pet/%s status=%s",
                    BASE_URL,
                    pet_id,
                    response.status,
                )
                return
        except urllib.error.HTTPError as error:
            LOGGER.info(
                "Cleanup delete response url=%s/pet/%s status=%s",
                BASE_URL,
                pet_id,
                error.code,
            )
            if error.code == 404:
                return
            raise

    def test_create_pet(self):
        payload = self.make_pet_payload(name="create-positive", status="available")

        created = self.request_json("POST", "/pet", payload=payload, expected_status=200)
        self.addCleanup(self.delete_pet_if_present, payload["id"])

        self.assertEqual(created["id"], payload["id"])
        self.assertEqual(created["name"], payload["name"])
        self.assertEqual(created["status"], payload["status"])

    def test_create_pet_with_duplicate_id_overwrites_existing_record(self):
        original_payload = self.make_pet_payload(name="duplicate-original", status="available")
        replacement_payload = {
            **original_payload,
            "name": "duplicate-replacement",
            "status": "sold",
        }

        first_create = self.request_json("POST", "/pet", payload=original_payload, expected_status=200)
        self.addCleanup(self.delete_pet_if_present, original_payload["id"])
        second_create = self.request_json("POST", "/pet", payload=replacement_payload, expected_status=200)
        fetched = self.request_json("GET", f"/pet/{original_payload['id']}", expected_status=200)

        self.assertEqual(first_create["id"], original_payload["id"])
        self.assertEqual(second_create["id"], original_payload["id"])
        self.assertEqual(second_create["name"], "duplicate-replacement")
        self.assertEqual(second_create["status"], "sold")
        self.assertEqual(fetched["name"], "duplicate-replacement")
        self.assertEqual(fetched["status"], "sold")

    def test_get_pet_by_id(self):
        payload = self.create_pet(name="read-positive", status="available")

        pet = self.request_json("GET", f"/pet/{payload['id']}", expected_status=200)

        self.assertEqual(pet["id"], payload["id"])
        self.assertEqual(pet["name"], payload["name"])
        self.assertEqual(pet["status"], payload["status"])

    def test_update_pet(self):
        payload = self.create_pet(name="before-update", status="available")
        updated_payload = {
            **payload,
            "name": "after-update",
            "status": "sold",
        }

        updated = self.request_json("PUT", "/pet", payload=updated_payload, expected_status=200)
        fetched = self.request_json("GET", f"/pet/{payload['id']}", expected_status=200)

        self.assertEqual(updated["name"], "after-update")
        self.assertEqual(updated["status"], "sold")
        self.assertEqual(fetched["name"], "after-update")
        self.assertEqual(fetched["status"], "sold")

    def test_delete_pet(self):
        payload = self.create_pet(name="delete-positive", status="available")

        deleted = self.request_json("DELETE", f"/pet/{payload['id']}", expected_status=200)
        not_found = self.request_json("GET", f"/pet/{payload['id']}", expected_status=404)

        self.assertEqual(deleted["code"], 200)
        self.assertEqual(deleted["message"], str(payload["id"]))
        self.assertEqual(not_found["message"], "Pet not found")

    def test_get_pet_with_nonexistent_id_returns_404(self):
        not_found = self.request_json("GET", "/pet/999999999999999", expected_status=404)

        self.assertEqual(not_found["message"], "Pet not found")

    def test_get_pet_with_invalid_id_format_returns_404(self):
        response = self.request_json("GET", "/pet/abc", expected_status=404)

        self.assertIn("NumberFormatException", response["message"])

    def test_create_pet_without_body_returns_405(self):
        response = self.request_json(
            "POST",
            "/pet",
            raw_body=b"",
            expected_status=405,
            headers={"Content-Type": "application/json"},
        )

        self.assertEqual(response["message"], "no data")

    def test_update_pet_without_body_returns_405(self):
        response = self.request_json(
            "PUT",
            "/pet",
            raw_body=b"",
            expected_status=405,
            headers={"Content-Type": "application/json"},
        )

        self.assertEqual(response["message"], "no data")

    def test_delete_pet_with_nonexistent_id_returns_404(self):
        response = self.request_json("DELETE", "/pet/999999999999999", expected_status=404)

        self.assertIsNone(response)


if __name__ == "__main__":
    unittest.main()
