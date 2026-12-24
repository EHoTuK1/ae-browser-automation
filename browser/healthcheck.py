"""Проверяет доступность протокола Playwright, существующей вкладки и noVNC."""

from pathlib import Path
from urllib.request import urlopen

from playwright.sync_api import Error, sync_playwright


def main() -> int:
    """Вернуть 0, если новый клиент видит существующую вкладку."""
    try:
        with urlopen("http://127.0.0.1:6080/", timeout=2):
            pass
        endpoint = Path("/run/playwright/endpoint").read_text(encoding="utf-8").strip()
        with sync_playwright() as playwright:
            browser = playwright.firefox.connect(endpoint, timeout=5000)
            if not any(context.pages for context in browser.contexts):
                print("Playwright не видит открытых вкладок")
                return 1
    except (OSError, Error) as error:
        print(f"Браузер ещё недоступен: {error}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
