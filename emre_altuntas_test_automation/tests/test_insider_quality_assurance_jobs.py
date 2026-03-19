from __future__ import annotations

from pages.careers_page import CareersPage
from pages.home_page import HomePage
from pages.jobs_page import JobsPage
from pages.lever_application_page import LeverApplicationPage


def test_quality_assurance_jobs_redirect_to_lever_application(driver) -> None:
    home_page = HomePage(driver)
    careers_page = CareersPage(driver)
    jobs_page = JobsPage(driver)
    lever_application_page = LeverApplicationPage(driver)

    home_page.load()
    home_page.assert_home_page_loaded()

    careers_page.load()
    careers_page.go_to_open_roles()

    jobs_page.filter_quality_assurance_jobs()
    jobs_page.validate_filtered_job_list()
    jobs_page.click_apply_for_first_matching_job()

    lever_application_page.assert_redirected_to_application_form()
    lever_application_page.open_application_form()
    lever_application_page.assert_application_form_visible()
