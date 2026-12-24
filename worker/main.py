"""Подключается к открытой вкладке Camoucat и выводит результаты поиска."""

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import Browser, Error, Locator, Page, TimeoutError, sync_playwright


ENDPOINT_PATH = Path("/run/playwright/endpoint")
GOOGLE_URL = "https://www.google.com/"
DEFAULT_QUERY = "Python Playwright documentation"
ACTION_TIMEOUT = 15000
NAVIGATION_TIMEOUT = 25000


def current_page(browser: Browser, tab_number: int | None) -> Page:
    """Получить нужную вкладку или сообщить о неоднозначном состоянии фокуса."""
    pages = browser.contexts[0].pages if browser.contexts else []
    if not pages:
        raise RuntimeError("В постоянном контексте нет открытой вкладки")
    if tab_number is not None:
        if not 1 <= tab_number <= len(pages):
            raise RuntimeError(f"Номер вкладки должен быть от 1 до {len(pages)}")
        return pages[tab_number - 1]
    if len(pages) == 1:
        return pages[0]
    focused = []
    visible = []
    for page in pages:
        try:
            has_focus, displayed = page.locator("html").evaluate(
                "(root) => [root.ownerDocument.hasFocus(), !root.ownerDocument.hidden]",
                timeout=2000,
            )
        except Error:
            continue
        if has_focus and displayed:
            focused.append(page)
        if displayed:
            visible.append(page)
    if len(focused) == 1:
        return focused[0]
    if len(visible) == 1:
        return visible[0]
    raise RuntimeError(f"Активная вкладка неоднозначна. Укажите --tab с номером от 1 до {len(pages)}")


def obstacles(page: Page) -> tuple[Locator, Locator]:
    """Вернуть видимые признаки запроса согласия и CAPTCHA."""
    consent = page.get_by_role(
        "button",
        name=re.compile(r"^(Accept all|Reject all|Принять все|Отклонить все)$", re.I),
    ).filter(visible=True)
    captcha = page.locator(
        'form[action*="/sorry/"], #captcha-form, iframe[title*="recaptcha" i]'
    ).filter(visible=True)
    return consent, captcha


def check_obstacles(page: Page, consent: Locator, captcha: Locator) -> None:
    """Указать причину, по которой оператору нужно проверить вкладку."""
    url = urlsplit(page.url)
    if url.path.startswith("/sorry/") or captcha.count():
        raise RuntimeError("Google показал CAPTCHA или проверку трафика. Проверьте вкладку через noVNC")
    if (url.hostname or "").startswith("consent.google.") or consent.count():
        raise RuntimeError("Google запросил согласие на cookies. Выберите вариант в noVNC")


def wait_for_content(content: Locator, consent: Locator, captcha: Locator) -> None:
    """Дождаться контента или страницы, требующей вмешательства оператора."""
    try:
        content.or_(consent).or_(captcha).first.wait_for(state="visible")
    except TimeoutError:
        check_obstacles(content.page, consent, captcha)
        raise
    check_obstacles(content.page, consent, captcha)


def search(page: Page, query: str, consent: Locator, captcha: Locator) -> None:
    """Открыть Google в текущей вкладке и отправить один поисковый запрос."""
    page.bring_to_front()
    response = page.goto(GOOGLE_URL, wait_until="domcontentloaded")
    check_obstacles(page, consent, captcha)
    if response is not None and not response.ok:
        raise RuntimeError(f"Google недоступен, HTTP {response.status}")
    fields = page.get_by_role("combobox").or_(page.get_by_role("searchbox")).or_(
        page.get_by_role("textbox")
    )
    field = fields.and_(page.locator('[name="q"]')).filter(visible=True)
    wait_for_content(field, consent, captcha)
    field.first.fill(query)
    field.first.press("Enter")


def results(page: Page, consent: Locator, captcha: Locator) -> list[tuple[str, str]]:
    """Вернуть до пяти обычных результатов в порядке их отображения."""
    organic = page.locator("#rso")
    links = organic.get_by_role("link").filter(
        has=page.get_by_role("heading", level=3).filter(visible=True),
        visible=True,
    )
    wait_for_content(links, consent, captcha)
    candidates = links.evaluate_all(
        "(links) => links.map(link => [link.querySelector('h3')?.innerText.trim(), link.href])"
    )
    found = {}
    for title, href in candidates:
        url = urlsplit(href)
        if url.hostname == urlsplit(page.url).hostname and url.path == "/url":
            params = parse_qs(url.query)
            href = (params.get("url") or params.get("q") or [""])[0]
            url = urlsplit(href)
        if title and url.scheme in {"http", "https"} and url.hostname:
            found.setdefault(href, title)
            if len(found) == 5:
                break
    if not found:
        raise RuntimeError("В поисковой выдаче нет доступных ссылок")
    return [(title, href) for href, title in found.items()]


def main() -> int:
    """Подключиться к существующей вкладке и вывести результаты."""
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("query", nargs="?", help=f"поисковый запрос, по умолчанию {DEFAULT_QUERY}")
    mode.add_argument("--current", action="store_true", help="прочитать результаты из открытой страницы")
    parser.add_argument("--tab", type=int, help="номер существующей вкладки в списке Playwright, начиная с 1")
    args = parser.parse_args()
    stage = "подключение к Camoucat"
    try:
        endpoint = ENDPOINT_PATH.read_text(encoding="utf-8").strip()
        with sync_playwright() as playwright:
            browser = playwright.firefox.connect(endpoint, timeout=10000)
            page = current_page(browser, args.tab)
            page.set_default_timeout(ACTION_TIMEOUT)
            page.set_default_navigation_timeout(NAVIGATION_TIMEOUT)
            consent, captcha = obstacles(page)
            if not args.current:
                stage = "поиск в Google"
                search(page, args.query or DEFAULT_QUERY, consent, captcha)
            stage = "чтение результатов"
            for title, url in results(page, consent, captcha):
                print(f"{title}\t{url}")
    except TimeoutError as error:
        print(f"Истекло время ожидания ({stage}). Проверьте вкладку через noVNC. {error}", file=sys.stderr)
        return 1
    except (OSError, Error, RuntimeError) as error:
        print(f"Ошибка ({stage}). {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
