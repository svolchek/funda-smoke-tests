import re
from playwright.sync_api import Page
from pages.base_page import BasePage


class PropertyDetailPage(BasePage):
    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.price = page.locator("div.flex-col.font-bold.text-xl").first
        self.area_item = page.locator("li").filter(has_text=re.compile(r"wonen", re.I)).first
        self.energy_label_item = page.locator("li").filter(has_text=re.compile(r"energielabel", re.I)).first
