# Load Test Project

This project contains a Locust-based load test suite for the `n11.com` search module.

Scope:
- Homepage header search bar
- Search execution from the homepage
- Listing results after search

The implementation is aligned with this flow:

`homepage -> header search -> search results / empty results`

## Setup

```bash
uv sync
```

## Test Scenarios

1. Valid product search
Search for a valid keyword such as `laptop` and verify that the search results page is returned successfully.

2. Popular product searches
Search for frequently used keywords such as `iphone`, `laptop`, and `tablet`, and verify that result listings are returned correctly.

3. No-result search
Search for a meaningless keyword such as `asdasd123xyz` and verify that the system returns an explicit empty-result response.

4. Empty search
Trigger search with an empty query and verify that the system returns a stable homepage or search outcome response without failing.

5. Long and complex search
Search using a `100+` character string and verify that the system responds safely and returns a valid search outcome.

6. Special character search
Search using special characters such as `@#$%^&*()` and verify that the system handles the request safely and returns a valid search outcome.

7. Sequential search behavior
Run back-to-back searches such as `laptop -> tablet -> iphone` and verify that each search produces a valid result listing.

## What Is Validated

- HTTP response success
- Search outcome page detection
- Expected content markers in the response body
- Result listing markers for valid searches
- Explicit empty-result markers for no-result searches
- Cloudflare or bot-protection pages
- Request failures correctly marked in Locust

## Run

Web UI:

```bash
uv run locust -f locustfile.py
```

Headless, 1 user:

```bash
uv run locust -f locustfile.py --headless -u 1 -r 1 -t 1m
```

Generate HTML report:

```bash
./run_html_report.sh
```

Generate HTML report with custom settings:

```bash
USERS=1 SPAWN_RATE=1 DURATION=2m REPORT_FILE=html-report/n11-search.html ./run_html_report.sh
```

Run with a different default search term:

```bash
SEARCH_TERM=laptop uv run locust -f locustfile.py --headless -u 1 -r 1 -t 1m
```

## Environment Variables

- `TARGET_HOST`: Default `https://www.n11.com`
- `SEARCH_ROUTE`: Default site search route
- `SEARCH_TERM`: Default `laptop`
- `POPULAR_TERMS`: Default `iphone,laptop,tablet`
- `SEQUENTIAL_TERMS`: Default `laptop,tablet,iphone`
- `NO_RESULT_TERM`: Default `asdasd123xyz`
- `SPECIAL_CHAR_TERM`: Default `@#$%^&*()`
- `LONG_SEARCH_TERM`: Default sample string with `100+` characters
- `REPORT_DIR`: Default `html-report`
- `REPORT_FILE`: Default `html-report/locust-report.html`
- `USERS`: Default `1`
- `SPAWN_RATE`: Default `1`
- `DURATION`: Default `1m`

## Notes

- This project does not cover login, cart, or checkout flows.
- The focus is only the search module behavior and listing search results after the search action.
- Response times are still visible in Locust reports, but they are not used as a hard fail criterion.
