# QA Case Collection

This repository contains three separate QA-focused projects:

- `emre_altuntas_API`: API test suite for Swagger Petstore
- `emre_altuntas_load_test`: Locust-based load test project for the `n11.com` search flow
- `emre_altuntas_test_automation`: Selenium + Pytest UI automation project for the Insider QA case

## Project Structure

### 1. API Tests

Path: `emre_altuntas_API`

Purpose:
- Covers core CRUD and negative scenarios for Swagger Petstore `pet` endpoints

Run:

```bash
cd emre_altuntas_API
python3 -m unittest discover -s tests -v
```

Report run:

```bash
cd emre_altuntas_API
python3 run_tests.py
```

Details:
- See `emre_altuntas_API/README.md`

### 2. Load Tests

Path: `emre_altuntas_load_test`

Purpose:
- Covers load and behavior checks for the `n11.com` homepage search flow

Setup:

```bash
cd emre_altuntas_load_test
uv sync
```

Run:

```bash
cd emre_altuntas_load_test
uv run locust -f locustfile.py
```

Headless example:

```bash
cd emre_altuntas_load_test
uv run locust -f locustfile.py --headless -u 1 -r 1 -t 1m
```

Details:
- See `emre_altuntas_load_test/README.md`

### 3. UI Test Automation

Path: `emre_altuntas_test_automation`

Purpose:
- Covers the Insider QA case with Selenium, Pytest, and Page Object Model structure

Setup:

```bash
cd emre_altuntas_test_automation
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run:

```bash
cd emre_altuntas_test_automation
pytest -v --browser=chrome
```

Headless example:

```bash
cd emre_altuntas_test_automation
pytest -v --browser=chrome --headless
```

Details:
- See `emre_altuntas_test_automation/README.md`

## Notes

- Each project is independent and has its own setup and execution steps.
- Project-specific details, assumptions, and report outputs are documented in each folder's `README.md`.
