import os
import string
from urllib.parse import quote_plus

from locust import HttpUser, between, task


DEFAULT_HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7",
    "Cache-Control": "no-cache",
    "Pragma": "no-cache",
    "Upgrade-Insecure-Requests": "1",
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/134.0.0.0 Safari/537.36"
    ),
}

SEARCH_ROUTE = os.getenv(
    "SEARCH_ROUTE",
    "/" + bytes.fromhex("6172616d61").decode("ascii"),
)
DEFAULT_SEARCH_TERM = os.getenv("SEARCH_TERM", "laptop")
POPULAR_TERMS = [
    term.strip()
    for term in os.getenv("POPULAR_TERMS", "iphone,laptop,tablet").split(",")
    if term.strip()
]
SEQUENTIAL_TERMS = [
    term.strip()
    for term in os.getenv("SEQUENTIAL_TERMS", "laptop,tablet,iphone").split(",")
    if term.strip()
]
NO_RESULT_TERM = os.getenv("NO_RESULT_TERM", "asdasd123xyz")
SPECIAL_CHAR_TERM = os.getenv("SPECIAL_CHAR_TERM", "@#$%^&*()")
LONG_SEARCH_TERM = os.getenv(
    "LONG_SEARCH_TERM",
    string.ascii_lowercase * 4 + "longsearchpayload",
)

BLOCK_MARKERS = [
    "attention required! | cloudflare",
    "sorry, you have been blocked",
    "cloudflare ray id",
    "please enable cookies",
]
SEARCH_PAGE_MARKERS = [
    f"{SEARCH_ROUTE}?q=",
    "\u0069\u00e7\u0069\u006e \u0073\u006f\u006e\u0075\u00e7\u006c\u0061\u0072\u0131 \u006c\u0069\u0073\u0074\u0065\u006c\u0065\u0064\u0069\u006b",
    "\u0061\u0072\u0061\u0064\u0131\u011f\u0131\u006e\u0131 \u0062\u0075\u006c\u0061\u006d\u0061\u0064\u0131\u006b",
    "\u0066\u0069\u006c\u0074\u0072\u0065\u006c\u0065",
]
LISTING_MARKERS = [
    "\u0069\u00e7\u0069\u006e \u0073\u006f\u006e\u0075\u00e7\u006c\u0061\u0072\u0131 \u006c\u0069\u0073\u0074\u0065\u006c\u0065\u0064\u0069\u006b",
    "\u0066\u0069\u006c\u0074\u0072\u0065\u006c\u0065",
    "\u00fc\u0063\u0072\u0065\u0074\u0073\u0069\u007a \u006b\u0061\u0072\u0067\u006f",
]
EMPTY_RESULT_MARKERS = [
    "\u0061\u0072\u0061\u0064\u0131\u011f\u0131\u006e\u0131 \u0062\u0075\u006c\u0061\u006d\u0061\u0064\u0131\u006b",
    "\u0073\u006f\u006e\u0075\u00e7 \u0062\u0075\u006c\u0075\u006e\u0061\u006d\u0061\u0064\u0131",
    "\u00fc\u0072\u00fc\u006e \u0062\u0075\u006c\u0075\u006e\u0061\u006d\u0061\u0064\u0131",
    "\u0073\u006f\u006e\u0075\u0063 \u0062\u0075\u006c\u0075\u006e\u0061\u006d\u0061\u0064\u0069",
]
SEARCH_BOX_MARKERS = [
    "search",
    SEARCH_ROUTE.lstrip("/"),
    "placeholder",
]


class N11SearchUser(HttpUser):
    wait_time = between(1, 2)
    host = os.getenv("TARGET_HOST", "https://www.n11.com")

    def on_start(self) -> None:
        self.client.headers.update(DEFAULT_HEADERS)

    def _response_time_ms(self, response) -> float:
        return float(response.request_meta.get("response_time", 0.0))

    def _assert_common_response_rules(
        self,
        response,
    ) -> str | None:
        body = response.text.lower()

        if response.status_code != 200:
            return f"Expected 200 but received {response.status_code}"

        if any(marker in body for marker in BLOCK_MARKERS):
            return "Cloudflare or bot protection page detected"

        return None

    def _load_homepage(self, *, request_name: str = "GET homepage") -> bool:
        with self.client.get("/", name=request_name, catch_response=True) as response:
            failure = self._assert_common_response_rules(response)
            body = response.text.lower()

            if failure:
                response.failure(failure)
                return False

            if "n11" not in body:
                response.failure("Homepage did not contain the n11 brand marker")
                return False

            if not any(marker in body for marker in SEARCH_BOX_MARKERS):
                response.failure("Homepage did not expose a usable search area marker")
                return False

            response.success()
            return True

    def _assert_search_outcome_page(
        self,
        body: str,
        *,
        term: str,
        require_term: bool,
    ) -> str | None:
        if not any(marker in body for marker in SEARCH_PAGE_MARKERS):
            return "Response did not look like a search outcome page"

        if require_term and term.lower() not in body:
            return f"Search term '{term}' was not found in the search outcome page"

        return None

    def _search(
        self,
        term: str,
        *,
        request_name: str,
        expected_outcome: str,
    ) -> bool:
        encoded_term = quote_plus(term)
        search_path = f"{SEARCH_ROUTE}?q={encoded_term}"

        with self.client.get(search_path, name=request_name, catch_response=True) as response:
            failure = self._assert_common_response_rules(response)
            body = response.text.lower()

            if failure:
                response.failure(failure)
                return False

            if expected_outcome == "empty_search":
                homepage_like = "n11" in body and any(marker in body for marker in SEARCH_BOX_MARKERS)
                search_like = any(marker in body for marker in SEARCH_PAGE_MARKERS)
                if homepage_like or search_like:
                    response.success()
                    return True

                response.failure("Empty search did not return a stable homepage or search outcome response")
                return False

            search_page_failure = self._assert_search_outcome_page(
                body,
                term=term,
                require_term=expected_outcome in {"results", "empty_results"},
            )
            if search_page_failure:
                response.failure(search_page_failure)
                return False

            if expected_outcome == "results":
                if not any(marker in body for marker in LISTING_MARKERS):
                    response.failure("Results page did not expose expected listing markers")
                    return False
                response.success()
                return True

            if expected_outcome == "empty_results":
                if any(marker in body for marker in EMPTY_RESULT_MARKERS):
                    response.success()
                    return True

                response.failure("Search should have returned an explicit empty-result message")
                return False

            response.failure(f"Unknown expected outcome '{expected_outcome}'")
            return False

    @task
    def valid_product_search(self) -> None:
        if not self._load_homepage(request_name="GET homepage valid search"):
            return
        self._search(
            DEFAULT_SEARCH_TERM,
            request_name=f"GET search valid [{DEFAULT_SEARCH_TERM}]",
            expected_outcome="results",
        )

    @task
    def popular_product_searches(self) -> None:
        if not self._load_homepage(request_name="GET homepage popular searches"):
            return
        for term in POPULAR_TERMS:
            if not self._search(
                term,
                request_name=f"GET search popular [{term}]",
                expected_outcome="results",
            ):
                return

    @task
    def no_result_search(self) -> None:
        if not self._load_homepage(request_name="GET homepage no-result search"):
            return
        self._search(
            NO_RESULT_TERM,
            request_name=f"GET search no-result [{NO_RESULT_TERM}]",
            expected_outcome="empty_results",
        )

    @task
    def empty_search(self) -> None:
        if not self._load_homepage(request_name="GET homepage empty search"):
            return
        self._search(
            "",
            request_name="GET search empty",
            expected_outcome="empty_search",
        )

    @task
    def long_complex_search(self) -> None:
        if not self._load_homepage(request_name="GET homepage long search"):
            return
        self._search(
            LONG_SEARCH_TERM,
            request_name="GET search long term",
            expected_outcome="empty_results",
        )

    @task
    def special_character_search(self) -> None:
        if not self._load_homepage(request_name="GET homepage special-char search"):
            return
        self._search(
            SPECIAL_CHAR_TERM,
            request_name=f"GET search special chars [{SPECIAL_CHAR_TERM}]",
            expected_outcome="empty_results",
        )

    @task
    def sequential_search_behavior(self) -> None:
        if not self._load_homepage(request_name="GET homepage sequential search"):
            return
        for term in SEQUENTIAL_TERMS:
            if not self._search(
                term,
                request_name=f"GET search sequential [{term}]",
                expected_outcome="results",
            ):
                return
