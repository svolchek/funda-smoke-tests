import pytest
from playwright.sync_api import Page, expect
from pages.home_page import HomePage
from pages.search_results_page import SearchResultsPage
from models.price_range import PriceRange
from testdata.price_boundaries import PRICE_BOUNDARIES


@pytest.fixture
def home(page: Page) -> HomePage:
    return HomePage(page)


def _navigate_to_amsterdam_results(home: HomePage) -> None:
    home.fill_search("Amsterdam")
    expect(home.search_suggestions.first).to_be_visible(timeout=10_000)
    with home.page.expect_navigation(timeout=10_000):
        home.search_suggestions.first.click()


@pytest.mark.filters
class TestPriceFilter:
    @pytest.mark.parametrize(
        "price_range",
        PRICE_BOUNDARIES,
        ids=["normal_range", "only_min_set", "only_max_set", "min_greater_than_max"],
    )
    def test_price_filter_boundary_values(
        self,
        home: HomePage,
        price_range: PriceRange,
    ) -> None:
        _navigate_to_amsterdam_results(home)
        srp = SearchResultsPage(home.page)
        pf = srp.price_filter

        home.page.wait_for_load_state("networkidle", timeout=15_000)
        expect(pf.button).to_be_visible(timeout=10_000)
        pf.button.focus()
        home.page.keyboard.press("Enter")
        expect(pf.button).to_have_attribute("aria-expanded", "true", timeout=10_000)

        expect(pf.price_min).to_be_visible(timeout=10_000)

        if price_range.min:
            pf.price_min.fill(price_range.min)
            # filling min may trigger a live filter navigation — wait for the
            # popup to remain (or reappear) before touching the max field
            expect(pf.price_min).to_be_visible(timeout=8_000)

        if price_range.max:
            pf.price_max.click()
            pf.price_max.fill(price_range.max)
            # blur the field so funda's live validation logic fires
            home.page.keyboard.press("Tab")

        if price_range.should_show_error:
            expect(pf.validation_error).to_be_visible(timeout=5_000)
            expect(pf.validation_error).to_contain_text(
                "Kies een lagere minimum- of een hogere maximumwaarde."
            )
        else:
            expect(pf.validation_error).not_to_be_visible(timeout=3_000)

        home.page.keyboard.press("Escape")
