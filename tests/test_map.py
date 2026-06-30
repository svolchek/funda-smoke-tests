import pytest
from playwright.sync_api import Page, expect
from pages.home_page import HomePage
from pages.search_results_page import SearchResultsPage


@pytest.fixture
def home(page: Page) -> HomePage:
    return HomePage(page)


@pytest.mark.map
class TestMapView:
    def test_map_loads_successfully_when_toggled(self, home: HomePage) -> None:
        home.fill_search("Amsterdam")
        expect(home.search_suggestions.first).to_be_visible(timeout=10_000)

        with home.page.expect_navigation(timeout=10_000):
            home.search_suggestions.first.click()

        srp = SearchResultsPage(home.page)
        expect(srp.map_toggle).to_be_visible(timeout=10_000)

        with home.page.expect_response(
            lambda resp: "maps.googleapis.com" in resp.url,
            timeout=15_000,
        ) as response_info:
            srp.map_toggle.click()

        assert response_info.value.status < 400, (
            f"maps.googleapis.com responded with {response_info.value.status}"
        )
