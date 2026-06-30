import re
from playwright.sync_api import Page


class PriceFilter:
    def __init__(self, page: Page) -> None:
        self.button = page.get_by_role("button", name=re.compile(r"Prijs|€")).first
        self.price_min = page.locator("[data-testid='FilterRangepriceMin'] input")
        self.price_max = page.locator("[data-testid='FilterRangepriceMax'] input")
        self.validation_error = page.locator("p.text-red-70")
