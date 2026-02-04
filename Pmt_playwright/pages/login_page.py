from Pmt_playwright.utils.helpers import log_message
from .base_page import BasePage


class LoginPage(BasePage):

    def goto_login_page(self, url: str):
        log_message(f"Navigating to: {url}")
        self.page.goto(url, timeout=180000, wait_until="domcontentloaded")

    def login_global_user(self, email: str, password: str):
        log_message("Logging in user...")
        self.page.locator("#email").fill(email)
        self.page.locator("#password").fill(password)
        self.page.locator("button:has-text('Log in')").click()
        log_message(f"User logged in successfully: {email}")

        # Your original popup handling
        try:
            self.page.get_by_role("button", name="Cancel Dialog").click()
            log_message("Closed pop-up dialog.")
        except Exception:
            log_message("Popup not displayed. Continuing...", level="WARN")
