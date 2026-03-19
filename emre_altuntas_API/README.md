# Swagger Petstore API Test Suite

This repository contains automated API tests for the `pet` endpoints of the Swagger Petstore service:

- Base URL: `https://petstore.swagger.io/v2`
- Test framework: `unittest`
- HTTP client: Python standard library `urllib`

## Covered Scenarios

- Create a pet
- Get a pet by ID
- Update an existing pet
- Delete a pet
- Create a pet with a duplicate ID and verify overwrite behavior
- Get a pet with a non-existent ID
- Get a pet with an invalid ID format
- Create a pet without a request body
- Update a pet without a request body
- Delete a pet with a non-existent ID

## Notes

Swagger Petstore is a public demo service, so behavior may differ from stricter production APIs.
One important example is duplicate ID handling:

- Re-sending `POST /pet` with an existing `id` does not return `409 Conflict`
- The existing record is overwritten by the latest payload

The test suite reflects the observed live behavior of the service.

## Run The Tests

Run the suite directly with `unittest`:

```bash
python3 -m unittest discover -s tests -v
```

Run the suite and generate reports:

```bash
python3 run_tests.py
```

Generated reports:

- `reports/report.json`
- `reports/report.xml`
- `reports/report.html`

## Configuration

You can override the target environment with `PETSTORE_BASE_URL`:

```bash
PETSTORE_BASE_URL=https://petstore.swagger.io/v2 python3 run_tests.py
```

You can also change the log level if needed:

```bash
LOG_LEVEL=DEBUG python3 run_tests.py
```
