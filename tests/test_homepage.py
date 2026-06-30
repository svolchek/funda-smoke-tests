import re

import pytest
from playwright.sync_api import Page, expect
from pages.home_page import HomePage


@pytest.fixture
def home(page: Page) -> HomePage:
    return HomePage(page)


@pytest.mark.homepage
class TestHomepageLoads:
    def test_title_contains_funda(self, home: HomePage) -> None:
        home.page.wait_for_load_state("load")
        expect(home.page).to_have_title(re.compile("funda", re.IGNORECASE), timeout=10000)


@pytest.mark.homepage
class TestSearchBar:
    def test_search_bar_is_visible_and_accepts_input(self, home: HomePage) -> None:
        expect(home.search_input).to_be_visible()
        home.fill_search("Amsterdam")
        expect(home.search_input).to_have_value("Amsterdam")


@pytest.mark.homepage
class TestNavigation:
    # Expected Dutch nav labels — partial, case-insensitive substring match
    EXPECTED_LABELS = ["kopen", "huren"]

    def test_main_navigation_links_are_present(self, home: HomePage) -> None:
        expect(home.nav_links.first).to_be_visible()
        home.page.wait_for_function(
            "document.querySelectorAll('header nav a').length > 5"
        )

        texts = []
        for i in range(home.nav_links.count()):
            text = home.nav_links.nth(i).inner_text().strip().lower()
            if text:
                texts.extend(text.split('\n'))
        texts = [t.strip() for t in texts if t.strip()]
        combined = " ".join(texts)
        for label in self.EXPECTED_LABELS:
            assert label in combined, (
                f"Expected nav label '{label}' not found. Found: {texts}"
            )

@pytest.mark.homepage
@pytest.mark.skip_cookie_dismiss
class TestCookieBanner:
    def test_cookie_banner_appears_and_can_be_dismissed(self, home: HomePage) -> None:
        home.goto()

        expect(home.cookie_banner).to_be_visible(timeout=10_000)
        home.accept_cookies()
        expect(home.cookie_banner).to_be_hidden()
