from playwright.sync_api import Page


class BasePage:
    _NAV_LINKS = "header nav button[data-track-type]"

    def __init__(self, page: Page) -> None:
        self.page = page
        self.nav_links = page.locator(self._NAV_LINKS)

    def visible_nav_link_texts(self) -> list[str]:
        return self.nav_links.filter(has=self.page.locator(":visible")).all_inner_texts()
