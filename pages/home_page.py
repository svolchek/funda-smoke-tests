import os
from playwright.sync_api import Page, Response
from pages.base_page import BasePage
from pages.components.cookie_banner import CookieBanner


class HomePage(BasePage):
    URL = os.getenv("BASE_URL", "https://www.funda.nl")

    _SEARCH_INPUT = (
        "input[data-testid='search-input'], "
        "input[placeholder*='stad'], "
        "input[placeholder*='plaats'], "
        "input[placeholder*='adres'], "
        "input[name='zoekterm']"
    )
    _SEARCH_SUGGESTIONS = "div[data-testid='SearchBox-location-suggestion']"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.cookie = CookieBanner(page)
        self.cookie_banner = self.cookie.banner
        self.cookie_accept = self.cookie.accept_button
        self.search_input = page.locator(self._SEARCH_INPUT).first
        self.search_suggestions = page.locator(self._SEARCH_SUGGESTIONS)

    def goto(self) -> Response:
        return self.page.goto(self.URL, wait_until="domcontentloaded")

    def accept_cookies(self) -> None:
        self.cookie.accept()

    def fill_search(self, query: str) -> None:
        self.search_input.click()
        self.search_input.fill(query)
