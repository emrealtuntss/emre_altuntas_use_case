from __future__ import annotations

from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CareersPage(BasePage):
    URL = "https://insiderone.com/careers/#open-roles"

    SEE_ALL_TEAMS_BUTTON = (By.XPATH, "//a[contains(., 'See all teams') or //span[contains(., 'See all teams')]]")
    SEE_LESS_BUTTON = (By.XPATH, "//*[self::button or self::a][contains(., 'See Less')]")
    OPEN_ROLES_SECTION = (By.XPATH, "//*[self::h2 or self::h3][contains(., 'Explore open roles')]")
    QA_TEAM_BLOCK = (By.XPATH, "//*[self::h3 or self::h4][contains(normalize-space(), 'Quality Assurance')]")
    QA_TEAM_CARD = (
        By.XPATH,
        "//*[self::h3 or self::h4][contains(normalize-space(), 'Quality Assurance')]"
        "/ancestor::*[self::div or self::article or self::section][.//a[contains(., 'Open Positions') or contains(., 'Open positions')]][1]",
    )
    QA_OPEN_POSITIONS_LINK = (By.XPATH, ".//a[contains(., 'Open Positions') or contains(., 'Open positions')]")

    def load(self) -> None:
        self.open(self.URL)
        self.wait_for_page_ready()
        self.dismiss_cookie_banner_if_present()

    def go_to_open_roles(self) -> None:
        self.scroll_to_element(self.OPEN_ROLES_SECTION)

        assert self.is_visible(self.SEE_ALL_TEAMS_BUTTON), "'See all teams' button is not visible."
        self.js_click(self.SEE_ALL_TEAMS_BUTTON)
        self.find(self.SEE_LESS_BUTTON)

        qa_block = self.scroll_to_element(self.QA_TEAM_BLOCK)
        assert qa_block.is_displayed(), "Quality Assurance team block is not visible on careers page."
        qa_card = self.scroll_to_element(self.QA_TEAM_CARD)
        open_positions_link = qa_card.find_element(*self.QA_OPEN_POSITIONS_LINK)
        assert open_positions_link.is_displayed(), "Quality Assurance open positions link is not visible."

        # The careers cards update their open-position counts asynchronously.
        WebDriverWait(self.driver, 12).until(
            lambda driver: qa_card.find_element(*self.QA_OPEN_POSITIONS_LINK).text.strip() != "0 Open Positions"
        )
        open_positions_link = qa_card.find_element(*self.QA_OPEN_POSITIONS_LINK)

        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", open_positions_link)
        self.driver.execute_script("arguments[0].click();", open_positions_link)
