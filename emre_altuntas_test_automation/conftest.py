from __future__ import annotations

from pathlib import Path

import pytest

from utils.driver_factory import create_driver


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--browser",
        action="store",
        default="chrome",
        choices=["chrome", "firefox"],
        help="Browser to run tests on.",
    )
    parser.addoption(
        "--headless",
        action="store_true",
        default=False,
        help="Run browser in headless mode.",
    )


@pytest.fixture(scope="session")
def screenshots_dir() -> Path:
    path = Path("artifacts/screenshots")
    path.mkdir(parents=True, exist_ok=True)
    return path


@pytest.fixture
def driver(request: pytest.FixtureRequest):
    browser = request.config.getoption("--browser")
    headless = request.config.getoption("--headless")

    web_driver = create_driver(browser=browser, headless=headless)
    web_driver.maximize_window()
    web_driver.implicitly_wait(0)

    yield web_driver

    web_driver.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[None]):
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)

    if report.failed and report.when in {"setup", "call"}:
        driver = item.funcargs.get("driver")
        screenshots_dir = item.funcargs.get("screenshots_dir") or Path("artifacts/screenshots")

        if driver and screenshots_dir:
            screenshots_dir.mkdir(parents=True, exist_ok=True)
            screenshot_name = f"{item.name}_{report.when}.png"
            screenshot_path = screenshots_dir / screenshot_name
            driver.save_screenshot(str(screenshot_path))
