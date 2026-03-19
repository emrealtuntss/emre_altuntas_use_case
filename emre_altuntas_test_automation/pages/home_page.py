from __future__ import annotations

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class HomePage(BasePage):
    URL = "https://insiderone.com/"

    HERO_TITLE = (By.XPATH, "//h1[contains(., 'customer engagement')]")
    MAIN_SECTION_HEADINGS = (
        (By.XPATH, "//h2[contains(translate(., 'abcdefghijklmnopqrstuvwxyz', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'), 'TRUSTED BY 2,000+ CUSTOMERS')]"),
        (By.XPATH, "//h2[contains(., 'Why more teams choose Insider One')]"),
        (By.XPATH, "//h2[contains(., 'Meet Sirius AI')] | //h2[contains(., 'Sirius AI')]"),
        (By.XPATH, "//h2[contains(., 'Unmatched channel breadth')]"),
        (By.XPATH, "//h2[contains(., 'What brands achieve with Insider One')]"),
    )

    def load(self) -> None:
        self.open(self.URL)
        self.wait_for_page_ready()
        self.dismiss_cookie_banner_if_present()

    def assert_home_page_loaded(self) -> None:
        self.wait_for_title_contains("Insider One")
        assert self.is_visible(self.HERO_TITLE), "Home page hero title is not visible."

        for heading in self.MAIN_SECTION_HEADINGS:
            self.scroll_to_element(heading)
            assert self.is_visible(heading), f"Main content block is not visible: {heading}"
