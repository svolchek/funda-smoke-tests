import re
import pytest
from playwright.sync_api import Page, expect
from pages.home_page import HomePage
from pages.search_results_page import SearchResultsPage
from pages.property_detail_page import PropertyDetailPage
from utils.text_parsing import extract_price_amount, extract_floor_area


@pytest.fixture
def home(page: Page) -> HomePage:
    return HomePage(page)


def _navigate_to_amsterdam_results(home: HomePage) -> None:
    home.fill_search("Amsterdam")
    expect(home.search_suggestions.first).to_be_visible(timeout=10_000)
    with home.page.expect_navigation(timeout=10_000):
        home.search_suggestions.first.click()


@pytest.mark.property_detail
class TestPropertyDetailDataConsistency:
    # Catches real bugs where listing summary data shown on a search card drifts
    # out of sync with the full listing data on the detail page — a data
    # consistency regression that DOM assertions alone wouldn't catch.

    def test_listing_data_consistent_between_card_and_detail_page(
        self, home: HomePage
    ) -> None:
        _navigate_to_amsterdam_results(home)

        srp = SearchResultsPage(home.page)
        card_address_el = srp.first_organic_card_address
        expect(card_address_el).to_be_visible(timeout=10_000)
        card_address = card_address_el.inner_text().strip()

        card = srp.get_card_container(card_address_el)
        card_price = srp.get_card_price_text(card)
        card_stats = srp.get_card_stats(card)

        # ── Navigate to detail page ──
        with home.page.expect_navigation(timeout=15_000):
            card_address_el.click()

        detail = PropertyDetailPage(home.page)
        expect(detail.price).to_be_visible(timeout=15_000)
        detail_price = detail.price.inner_text().strip()

        expect(detail.area_item).to_be_visible(timeout=10_000)
        detail_area = detail.area_item.inner_text().strip()

        try:
            expect(detail.energy_label_item).to_be_visible(timeout=3_000)
            detail_label = detail.energy_label_item.inner_text().strip()
        except AssertionError:
            detail_label = None

        # ── Assertions ──
        # Price: strip currency symbol, dots, "k.k." — compare raw digits
        assert extract_price_amount(card_price) == extract_price_amount(detail_price), (
            f"Price mismatch: card={card_price!r} detail={detail_price!r}"
        )

        # Floor area: card "52 m²" vs detail "52 m² wonen" — compare the number
        if card_stats:
            card_area = extract_floor_area(card_stats[0])
            detail_area_num = extract_floor_area(detail_area)
            if card_area and detail_area_num:
                assert card_area == detail_area_num, (
                    f"Floor area mismatch: card={card_stats[0]!r} detail={detail_area!r}"
                )

        # Energy label: card "C" vs detail "C energielabel" — strip the label suffix
        if detail_label and len(card_stats) >= 3:
            card_label = card_stats[-1].strip()
            detail_label_val = re.sub(
                r"(?i)\s*energielabel\s*", "", detail_label
            ).strip()
            if card_label and detail_label_val:
                assert card_label == detail_label_val, (
                    f"Energy label mismatch: card={card_label!r} detail={detail_label_val!r}"
                )
