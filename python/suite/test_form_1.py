import pytest
from playwright.sync_api import Page, expect


@pytest.mark.parametrize("i", range(10))
def test_login_1(page: Page, i: int):
    page.goto("/")
    page.locator("#email").fill(f"u{i}@example.com")
    page.locator("#password").fill("secret")
    page.locator("#submit").click()
    expect(page.locator("#greeting")).to_have_text(f"Hello, u{i}@example.com")
    expect(page.locator("#rows tr")).to_have_count(1000)
