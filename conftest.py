import os
from dotenv import load_dotenv
import pytest
from pages.components.cookie_banner import CookieBanner
from utils.allure_helpers import attach_screenshot_on_failure

load_dotenv()

BASE_URL: str = os.getenv("BASE_URL", "https://www.funda.nl")
USER_AGENT: str = os.getenv("FUNDA_USER_AGENT", "")


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {
        **browser_context_args,
        "locale": "nl-NL",
        "viewport": {"width": 1280, "height": 800},
        "user_agent": os.getenv("FUNDA_USER_AGENT", ""),
    }

@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    is_ci = os.getenv("CI", "false").lower() == "true" or os.getenv("TF_BUILD", "false").lower() == "true"
    return {
        **browser_type_launch_args,
        "headless": is_ci,
        "slow_mo": 0 if is_ci else 500,
    }


@pytest.fixture(autouse=True)
def dismiss_cookies(request, page):
    if request.node.get_closest_marker("skip_cookie_dismiss"):
        yield
        return

    page.goto(BASE_URL, wait_until="networkidle")
    CookieBanner(page).dismiss_if_present()

    yield


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    attach_screenshot_on_failure(item, report)
