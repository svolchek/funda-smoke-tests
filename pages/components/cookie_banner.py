from playwright.sync_api import Page


class CookieBanner:
    _BANNER = "#didomi-popup"
    _ACCEPT = (
        "button#didomi-notice-agree-button, "
        "button:has-text('Accepteer'), "
        "button:has-text('Alles accepteren'), "
        "button:has-text('Akkoord')"
    )

    def __init__(self, page: Page) -> None:
        self.page = page
        self.banner = page.locator(self._BANNER).first
        self.accept_button = page.locator(self._ACCEPT).first

    def accept(self) -> None:
        self.accept_button.click()
        self.banner.wait_for(state="hidden", timeout=5_000)

    def dismiss_if_present(self, timeout: int = 5000) -> None:
        if self.accept_button.is_visible(timeout=timeout):
            self.accept_button.click()
            self.page.wait_for_load_state("load")
