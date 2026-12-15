import json
import sys
from datetime import datetime
from pathlib import Path
from tempfile import mkdtemp

from pydoll.protocol.browser.types import DownloadBehavior
from pydoll.sync import Chrome, Tab

from browser_setup import NAVIGATION_TIMEOUT, create_browser_options, prepare_profile
from f_config import FINGERPRINTS
from singlefile import SINGLEFILE_DIR, SNAPSHOTS_DIR, get_tab_target_id, save_page

TIMEOUT = 30


def check_browserscan(tab: Tab) -> str:
    status = tab.query(
        "//div[strong[normalize-space(.)='Test Results:']]/strong[2][normalize-space(.)]",
        timeout=TIMEOUT,
    ).text().strip()
    if status != "Normal":
        raise AssertionError(f"Ожидался статус Normal, получен {status!r}")
    return status


def check_creepjs(tab: Tab) -> str:
    # Строка «0» завершает ожидание Pydoll, когда числовой результат равен нулю.
    rating_text = tab.wait_for_script(
        "Number.isFinite(window.Fingerprint?.headless?.stealthRating)"
        " && String(window.Fingerprint.headless.stealthRating)",
        timeout=TIMEOUT,
    )
    rating = float(rating_text)
    if rating >= 30:
        raise AssertionError(f"stealthRating = {rating:g}, ожидалось меньше 30")
    return f"stealthRating = {rating:g}"


def check_sannysoft(tab: Tab) -> str:
    failed_checks_json = tab.wait_for_script(
        """(() => {
            const cells = [...document.querySelectorAll('table td.result')];
            const webglCells = ['webgl-vendor', 'webgl-renderer'].map(
                id => document.getElementById(id)
            );
            const results = [...cells, ...webglCells];
            if (!cells.length || results.some(cell => !cell?.matches('.passed, .failed'))) {
                return null;
            }
            return JSON.stringify(results.filter(cell => cell.matches('.failed')).map(
                cell => `${cell.previousElementSibling.textContent.trim()} — ${cell.textContent.trim()}`
            ));
        })()""",
        timeout=TIMEOUT,
    )
    failed_checks = json.loads(failed_checks_json)
    if failed_checks:
        raise AssertionError("\n".join(failed_checks))
    return "Все проверки пройдены"


def check_pixelscan(tab: Tab) -> str:
    header = "#bot-check pxlscn-checker-header"
    read_result = """((allowStart, headerSelector) => {
        const header = document.querySelector(headerSelector);
        if (!header) return null;

        // The page keeps all states in the DOM and fades between them.
        const isVisible = element => {
            const style = getComputedStyle(element);
            return style.visibility === 'visible' && Number(style.opacity) >= 0.99
                && element.getClientRects().length > 0;
        };
        const results = header.querySelectorAll('.state-success, .state-error');
        for (const result of results) {
            const message = result.querySelector('h2')?.textContent.trim();
            if (message && isVisible(result)) {
                return JSON.stringify({passed: result.matches('.state-success'), message});
            }
        }
        const initial = header.querySelector('.state-default');
        return allowStart && initial && isVisible(initial)
            && initial.querySelector('button:not(:disabled)') ? 'start' : null;
    })"""
    result = tab.wait_for_script(f"{read_result}(true, {json.dumps(header)})", timeout=TIMEOUT)
    if result == "start":
        tab.query(f"{header} .state-default button:not(:disabled)", timeout=TIMEOUT).click()
        result = tab.wait_for_script(f"{read_result}(false, {json.dumps(header)})", timeout=TIMEOUT)

    report = json.loads(result)
    if not report["passed"]:
        raise AssertionError(report["message"])
    return report["message"]


def record_error(name: str, error: Exception, failures: list[Exception]) -> None:
    error.add_note(name)
    failures.append(error)
    status = "FAIL" if isinstance(error, AssertionError) else "ERROR"
    print(f"[{status}] {name}: {type(error).__name__}: {error}", file=sys.stderr, flush=True)


def test_browser() -> None:
    print(f"[CONFIG] Page load timeout: {NAVIGATION_TIMEOUT}s", flush=True)
    options = create_browser_options()
    options.add_argument(f"--load-extension={SINGLEFILE_DIR}")
    checks = (
        ("BrowserScan", "https://www.browserscan.net/bot-detection", check_browserscan),
        ("CreepJS", "https://abrahamjuliot.github.io/creepjs/", check_creepjs),
        ("SannySoft", "https://bot.sannysoft.com/", check_sannysoft),
        ("Pixelscan", "https://pixelscan.net/bot-check", check_pixelscan),
    )
    failures: list[Exception] = []

    try:
        if not (SINGLEFILE_DIR / "manifest.json").is_file():
            raise FileNotFoundError(f"SingleFile не найден в {SINGLEFILE_DIR}")
        prepare_profile()
        SNAPSHOTS_DIR.mkdir(parents=True, exist_ok=True)
        run_prefix = datetime.now().strftime("%Y%m%d-%H%M%S-")
        run_dir = Path(mkdtemp(prefix=run_prefix, dir=SNAPSHOTS_DIR))
        with Chrome(options=options) as browser:
            tab = browser.start()
            tab.apply_fingerprint(FINGERPRINTS['linux_container'])
            target_id = None if sys.platform == "linux" else get_tab_target_id(browser)
            browser.set_download_behavior(DownloadBehavior.ALLOW, download_path=str(run_dir))
            for name, url, check in checks:
                try:
                    tab.go_to(url, timeout=NAVIGATION_TIMEOUT)
                except Exception as error:
                    record_error(name, error, failures)
                    continue

                try:
                    result = check(tab)
                except Exception as error:
                    record_error(name, error, failures)
                else:
                    print(f"[OK] {name}: {result}", flush=True)

                destination = run_dir / f"{name.lower()}.html"
                try:
                    save_page(browser, tab, target_id, destination)
                except Exception as error:
                    record_error(f"{name} / SingleFile", error, failures)
                else:
                    print(f"[SAVED] {name}: {destination}", flush=True)
    except Exception as error:
        record_error("Chromium", error, failures)

    if failures:
        raise ExceptionGroup("Проверка браузера завершилась с ошибками", failures)


if __name__ == "__main__":
    try:
        test_browser()
    except ExceptionGroup:
        raise SystemExit(1) from None
