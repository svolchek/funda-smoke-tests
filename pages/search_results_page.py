from playwright.sync_api import Page
from pages.base_page import BasePage
from pages.components.price_filter import PriceFilter


class SearchResultsPage(BasePage):
    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.map_toggle = page.get_by_role("link", name="Kaart")
        self.price_filter = PriceFilter(page)

    @property
    def first_organic_card_address(self):
        return self.page.locator(
            "xpath=//*[@id='PageListings']"
            "//*[not(ancestor::section)][@data-testid='listingDetailsAddress']"
        ).first

    def get_card_container(self, address_element):
        return address_element.locator("xpath=ancestor::div[./h2][1]")

    def get_card_price_text(self, card) -> str:
        return card.locator("div.mt-2 div.font-semibold div.truncate").first.inner_text().strip()

    def get_card_stats(self, card) -> list[str]:
        items = card.locator("ul[class*='flex-wrap'] li")
        return [items.nth(i).inner_text().strip() for i in range(items.count())]
