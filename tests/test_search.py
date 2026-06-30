import pytest
from playwright.sync_api import Page, expect
from pages.home_page import HomePage


@pytest.fixture
def home(page: Page) -> HomePage:
    return HomePage(page)


@pytest.mark.search
class TestSearchSuggestions:
    def test_amsterdam_suggestions_are_all_relevant(self, home: HomePage) -> None:
        home.fill_search("Amsterdam")
        expect(home.search_suggestions.first).to_be_visible(timeout=10_000)

        count = home.search_suggestions.count()
        assert count == 10, f"Expected exactly 10 suggestions, got {count}"

        for i in range(count):
            text = home.search_suggestions.nth(i).inner_text().strip().lower()
            assert "amsterdam" in text, (
                f"Suggestion {i} does not contain 'amsterdam': '{text}'"
            )

    def test_amsterdam_nieuw_suggestions_are_all_relevant(self, home: HomePage) -> None:
        home.fill_search("amsterdam-nieuw")
        expect(home.search_suggestions.first).to_be_visible(timeout=10_000)

        count = home.search_suggestions.count()
        # maximum suggestion count is 10
        assert count == 10, f"Expected exactly 10 suggestions, got {count}"

        for i in range(count):
            text = home.search_suggestions.nth(i).inner_text().strip().lower()
            assert "amsterdam-nieuw" in text or "nieuw-amsterdam" in text, (
                f"Suggestion {i} does not contain 'amsterdam-nieuw' or "
                f"'nieuw-amsterdam': '{text}'"
            )
