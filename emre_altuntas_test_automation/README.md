# Insider QA Automation Case

This project contains a Selenium + Pytest automation solution for the Insider QA case.

## Features

- Page Object Model structure
- Chrome and Firefox support with a parameterized browser option
- Automatic screenshot capture when a test fails
- No BDD framework usage

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Selenium Manager downloads the required browser drivers automatically when possible.

## Run

Chrome:

```bash
pytest -v --browser=chrome
```

Firefox:

```bash
pytest -v --browser=firefox
```

Headless:

```bash
pytest -v --browser=chrome --headless
```

## Screenshots

Failure screenshots are saved under `artifacts/screenshots/`.

## Notes

The live Insider career flow changes over time. As of March 18, 2026, the jobs board may display locations as `Istanbul` or `Istanbul, Turkiye`, so the test validates the Istanbul location while keeping the Quality Assurance checks strict.
