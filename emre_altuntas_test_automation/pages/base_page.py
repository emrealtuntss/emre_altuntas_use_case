from __future__ import annotations

from typing import Iterable

from selenium.common.exceptions import TimeoutException
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class BasePage:
    def __init__(self, driver: WebDriver, timeout: int = 15) -> None:
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def open(self, url: str) -> None:
        self.driver.get(url)

    def wait_for_title_contains(self, value: str) -> None:
        self.wait.until(EC.title_contains(value))

    def wait_for_url_contains(self, value: str) -> None:
        self.wait.until(EC.url_contains(value))

    def find(self, locator: tuple[str, str]) -> WebElement:
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_all(self, locator: tuple[str, str]) -> list[WebElement]:
        self.wait.until(lambda driver: len(driver.find_elements(*locator)) > 0)
        return self.driver.find_elements(*locator)

    def click(self, locator: tuple[str, str]) -> None:
        element = self.wait.until(EC.element_to_be_clickable(locator))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        element.click()

    def js_click(self, locator: tuple[str, str]) -> None:
        element = self.wait.until(EC.presence_of_element_located(locator))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        self.driver.execute_script("arguments[0].click();", element)

    def text_of(self, locator: tuple[str, str]) -> str:
        return self.find(locator).text.strip()

    def is_visible(self, locator: tuple[str, str]) -> bool:
        try:
            return self.find(locator).is_displayed()
        except TimeoutException:
            return False

    def scroll_to_element(self, locator: tuple[str, str]) -> WebElement:
        element = self.wait.until(EC.presence_of_element_located(locator))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        return element

    def hover(self, locator: tuple[str, str]) -> None:
        element = self.find(locator)
        ActionChains(self.driver).move_to_element(element).perform()

    def wait_for_page_ready(self) -> None:
        self.wait.until(lambda driver: driver.execute_script("return document.readyState") == "complete")

    def dismiss_cookie_banner_if_present(self) -> None:
        possible_buttons: Iterable[tuple[str, str]] = (
            (By.XPATH, "//button[contains(., 'Accept')]"),
            (By.XPATH, "//button[contains(., 'Allow')]"),
            (By.XPATH, "//a[contains(., 'Accept')]"),
            (By.ID, "wt-cli-accept-all-btn"),
        )

        for locator in possible_buttons:
            try:
                button = WebDriverWait(self.driver, 2).until(EC.element_to_be_clickable(locator))
                button.click()
                return
            except TimeoutException:
                continue
