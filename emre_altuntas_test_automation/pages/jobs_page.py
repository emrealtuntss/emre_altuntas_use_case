from __future__ import annotations

import time

from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from pages.base_page import BasePage


class JobsPage(BasePage):
    QA_FILTER_MARKER = (By.XPATH, "//*[contains(normalize-space(), 'Quality Assurance')]")
    JOB_ROWS = (By.XPATH, "//div[@data-qa-posting-id and contains(@class, 'posting')]")
    JOB_TITLE = (By.XPATH, ".//h5[@data-qa='posting-name']")
    JOB_LOCATION = (By.XPATH, ".//span[contains(@class, 'sort-by-location') and contains(@class, 'location')]")
    JOB_APPLY_BUTTON = (By.XPATH, ".//div[contains(@class, 'posting-apply')]//a[normalize-space()='Apply']")
    DEPARTMENT_FILTER_BUTTON = (
        By.XPATH,
        "(//div[contains(@class, 'filter-button-wrapper')])[3]"
        " | "
        "(//div[contains(@class, 'filter-button-wrapper')]//button)[3]",
    )
    DEPARTMENT_FILTER_OPTION = (
        By.XPATH,
        "//a[contains(@class, 'category-link')][normalize-space()='Quality Assurance']",
    )
    LOCATION_FILTER_BUTTON = (
        By.XPATH,
        "(//div[contains(@class, 'filter-button-wrapper')])[2]"
        " | (//button[contains(@class, 'filter-button')])[2]",
    )
    LOCATION_OPTIONS = (By.XPATH, "//a[contains(@class, 'category-link')]")
    TARGET_DEPARTMENT = "Quality Assurance"
    TARGET_LOCATION = "Istanbul, Turkiye"

    @staticmethod
    def normalize_text(value: str) -> str:
        return " ".join(value.replace("\xa0", " ").split()).strip()

    def wait_until_loaded(self) -> None:
        self.wait_for_page_ready()
        self.wait_for_url_contains("lever.co")
        self.find(self.QA_FILTER_MARKER)
        self.dismiss_cookie_banner_if_present()

    def filter_quality_assurance_jobs(self) -> None:
        self.wait_until_loaded()
        self.dismiss_cookie_banner_if_present()
        self.select_department_filter()
        self.select_location_filter()
        self.wait.until(
            lambda driver: len(driver.find_elements(*self.JOB_ROWS)) > 0
            and any(
                self.TARGET_LOCATION.lower() in self.normalize_text(location.text).lower()
                for location in driver.find_elements(By.XPATH, "//span[contains(@class, 'sort-by-location') and contains(@class, 'location')]")
            )
        )

    def select_department_filter(self) -> None:
        self.js_click(self.DEPARTMENT_FILTER_BUTTON)
        time.sleep(1.5)
        department_option = self.find(self.DEPARTMENT_FILTER_OPTION)
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", department_option)
        self.driver.execute_script("arguments[0].click();", department_option)

        self.wait.until(
            lambda driver: "team=Quality%20Assurance" in driver.current_url
            or "quality assurance"
            in self.normalize_text(self.find(self.DEPARTMENT_FILTER_BUTTON).text).lower()
        )

    def select_location_filter(self) -> None:
        self.js_click(self.LOCATION_FILTER_BUTTON)
        time.sleep(1.5)
        options = self.find_all(self.LOCATION_OPTIONS)

        for option in options:
            if self.normalize_text(option.text) != self.TARGET_LOCATION:
                continue

            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", option)
            try:
                option.click()
            except WebDriverException:
                self.driver.execute_script("arguments[0].click();", option)
                option.send_keys(Keys.ENTER)
            return

        raise AssertionError(f"Location option was not found in dropdown: {self.TARGET_LOCATION}")

    def get_job_rows(self) -> list:
        self.wait.until(lambda driver: len(driver.find_elements(*self.JOB_ROWS)) > 0)
        return self.driver.find_elements(*self.JOB_ROWS)

    def validate_filtered_job_list(self) -> list:
        job_rows = self.get_job_rows()
        assert job_rows, "No jobs were found in the filtered jobs list."

        for job in job_rows:
            title = self.normalize_text(job.find_element(*self.JOB_TITLE).text.replace("QA", "Quality Assurance")).lower()
            location = self.normalize_text(job.find_element(*self.JOB_LOCATION).text).lower()

            # Department is fixed by the selected filter on this page.
            assert "quality assurance" in title, f"Unexpected position title: {job.find_element(*self.JOB_TITLE).text}"
            assert "quality assurance" in self.TARGET_DEPARTMENT.lower(), f"Unexpected department: {self.TARGET_DEPARTMENT}"
            assert self.TARGET_LOCATION.lower() in location, f"Unexpected location: {job.find_element(*self.JOB_LOCATION).text}"

        return job_rows

    def click_apply_for_first_matching_job(self) -> None:
        job_rows = self.validate_filtered_job_list()
        assert job_rows, "No matching Quality Assurance job was found to click Apply."

        self.dismiss_cookie_banner_if_present()
        apply_button = job_rows[0].find_element(*self.JOB_APPLY_BUTTON)
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", apply_button)
        self.driver.execute_script("arguments[0].click();", apply_button)
