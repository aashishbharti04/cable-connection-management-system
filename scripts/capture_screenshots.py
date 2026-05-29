"""Capture documentation screenshots with Playwright.

Prerequisites (one-time):
    pip install playwright
    python -m playwright install chromium

Usage:
    1. Seed and run the app:   python -m scripts.seed && uvicorn app.main:app --port 8123
    2. In another shell:       python -m scripts.capture_screenshots

Outputs PNGs to docs/screenshots/. Used to populate the README gallery.
"""

from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8123"
USERNAME, PASSWORD = "admin", "Password123"
OUT = Path(__file__).resolve().parent.parent / "docs" / "screenshots"
VIEWPORT = {"width": 1440, "height": 900}


def _set_theme(page, theme: str) -> None:
    page.evaluate("(t) => localStorage.setItem('theme', t)", theme)


def _login(page) -> None:
    page.goto(f"{BASE}/login", wait_until="networkidle")
    page.fill("#username", USERNAME)
    page.fill("#password", PASSWORD)
    page.click('button[type="submit"]')
    page.wait_for_url(f"{BASE}/dashboard", wait_until="networkidle")


def _shot(page, path: str, name: str) -> None:
    page.goto(f"{BASE}{path}", wait_until="networkidle")
    page.wait_for_timeout(700)  # let entrance animations settle
    page.screenshot(path=str(OUT / f"{name}.png"), full_page=True)
    print(f"captured {name}.png")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()

        # Public landing page — dark then light.
        ctx = browser.new_context(viewport=VIEWPORT, device_scale_factor=2)
        page = ctx.new_page()
        page.goto(BASE)
        _set_theme(page, "dark")
        _shot(page, "/", "landing-dark")
        _set_theme(page, "light")
        _shot(page, "/", "landing-light")
        ctx.close()

        # Authenticated pages.
        for theme in ("dark", "light"):
            ctx = browser.new_context(viewport=VIEWPORT, device_scale_factor=2)
            page = ctx.new_page()
            page.goto(BASE)
            _set_theme(page, theme)
            _login(page)
            suffix = f"-{theme}"
            _shot(page, "/dashboard", f"dashboard{suffix}")
            _shot(page, "/customers", f"customers{suffix}")
            _shot(page, "/maintenance", f"maintenance{suffix}")
            _shot(page, "/suggestions", f"suggestions{suffix}")
            ctx.close()

        # Mobile dashboard.
        ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page = ctx.new_page()
        page.goto(BASE)
        _set_theme(page, "dark")
        _login(page)
        _shot(page, "/dashboard", "dashboard-mobile")
        ctx.close()

        browser.close()


if __name__ == "__main__":
    main()
