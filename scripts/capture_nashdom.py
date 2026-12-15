import sys
import time
from datetime import datetime
from pathlib import Path
from tempfile import mkdtemp

from pydoll.protocol.browser.types import DownloadBehavior
from pydoll.sync import Chrome

from browser_setup import NAVIGATION_TIMEOUT, create_browser_options, prepare_profile
from f_config import FINGERPRINTS
from singlefile import SINGLEFILE_DIR, SNAPSHOTS_DIR, get_tab_target_id, save_page

NASHDOM_URL = (
    "https://xn--80az8a.xn--d1aqf.xn--p1ai/"
    "%D0%BD%D0%BE%D0%B2%D0%BE%D1%81%D1%82%D1%80%D0%BE%D0%B9%D0%BA%D0%B8/"
    "%D1%81%D1%82%D1%80%D0%BE%D1%8F%D1%89%D0%B8%D0%B5%D1%81%D1%8F/"
    "%D0%BD%D0%BE%D0%B2%D0%BE%D1%81%D0%B8%D0%B1%D0%B8%D1%80%D1%81%D0%BA/"
)
WAIT_SECONDS = 11


def capture_nashdom() -> Path:
    if not (SINGLEFILE_DIR / "manifest.json").is_file():
        raise FileNotFoundError(f"SingleFile не найден в {SINGLEFILE_DIR}")

    prepare_profile()
    options = create_browser_options()
    options.add_argument(f"--load-extension={SINGLEFILE_DIR}")
    SNAPSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    run_dir = Path(mkdtemp(prefix=datetime.now().strftime("%Y%m%d-%H%M%S-"), dir=SNAPSHOTS_DIR))
    destination = run_dir / "nashdom-novosibirsk.html"

    with Chrome(options=options) as browser:
        tab = browser.start()
        tab.apply_fingerprint(FINGERPRINTS["linux_container"])
        target_id = None if sys.platform == "linux" else get_tab_target_id(browser)
        browser.set_download_behavior(DownloadBehavior.ALLOW, download_path=str(run_dir))
        tab.go_to(NASHDOM_URL, timeout=NAVIGATION_TIMEOUT)
        time.sleep(WAIT_SECONDS)
        save_page(browser, tab, target_id, destination)

    return destination


if __name__ == "__main__":
    try:
        snapshot = capture_nashdom()
    except Exception as error:
        print(f"[ERROR] {type(error).__name__}: {error}", file=sys.stderr)
        raise SystemExit(1) from None
    print(f"[SAVED] {snapshot}")
