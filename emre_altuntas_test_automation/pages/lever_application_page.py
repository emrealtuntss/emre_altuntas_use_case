from __future__ import annotations

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class LeverApplicationPage(BasePage):
    APPLY_BUTTON = (
        By.XPATH,
        "//a[contains(translate(., 'abcdefghijklmnopqrstuvwxyz', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'), 'APPLY FOR THIS JOB')]"
        " | //button[contains(translate(., 'abcdefghijklmnopqrstuvwxyz', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'), 'APPLY FOR THIS JOB')]",
    )
    APPLICATION_FORM = (
        By.XPATH,
        "//form | //input[@name='name'] | //input[@name='email'] | //input[contains(@aria-label, 'Full name')]",
    )

    def assert_redirected_to_application_form(self) -> None:
        self.wait_for_page_ready()
        self.wait_for_url_contains("lever.co")
        self.dismiss_cookie_banner_if_present()
        assert self.is_visible(self.APPLY_BUTTON), "Apply for this job button is not visible on the Lever page."

    def open_application_form(self) -> None:
        self.dismiss_cookie_banner_if_present()
        self.js_click(self.APPLY_BUTTON)

    def assert_application_form_visible(self) -> None:
        self.dismiss_cookie_banner_if_present()
        assert self.is_visible(self.APPLICATION_FORM), "Lever application form is not visible."
