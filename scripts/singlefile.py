import time
from os import getenv
from pathlib import Path
from subprocess import run

from pydoll.sync import Chrome, Tab

from browser_setup import PROFILE_DIR, PROJECT_DIR

COMMAND_TIMEOUT = 30
SAVE_TIMEOUT = 90
SINGLEFILE_DIR = Path(getenv("AE_SINGLEFILE_DIR", str(PROFILE_DIR / "singlefile"))).resolve()
SINGLEFILE_ID = "mpiodijhokgodhhofbcjdecpffjipkle"
SNAPSHOTS_DIR = Path(getenv("AE_SNAPSHOTS_DIR", str(PROJECT_DIR / "snapshots"))).resolve()


def get_tab_target_id(browser: Chrome) -> str:
    # Extensions.triggerAction принимает цель типа tab. Pydoll Tab использует цель page.
    response = browser.execute_command(
        {"method": "Target.getTargets", "params": {"filter": [{"type": "tab"}]}},
        timeout=COMMAND_TIMEOUT,
    )
    targets = response["result"]["targetInfos"]  # type: ignore
    if len(targets) != 1:
        raise RuntimeError(f"Ожидалась одна вкладка Chromium, найдено {len(targets)}")
    return targets[0]["targetId"]


def save_page(browser: Chrome, tab: Tab, target_id: str | None, destination: Path) -> None:
    directory = destination.parent
    existing_files = set(directory.iterdir())
    url = tab.current_url()
    if target_id is None:
        tab.bring_to_front()
        run(
            [
                "xdotool", "search", "--onlyvisible", "--class", "^chromium$",
                "windowfocus", "--sync", "key", "--clearmodifiers", "ctrl+shift+y",
            ],
            check=True,
            timeout=COMMAND_TIMEOUT,
        )
    else:
        browser.execute_command(
            {
                "method": "Extensions.triggerAction",
                "params": {"id": SINGLEFILE_ID, "targetId": target_id},
            },
            timeout=COMMAND_TIMEOUT,
        )

    deadline = time.monotonic() + SAVE_TIMEOUT
    source_url = f"url: {url}".encode()
    while time.monotonic() < deadline:
        for path in directory.iterdir():
            if path in existing_files or path.suffix.lower() not in {".htm", ".html"}:
                continue
            with path.open("rb") as archive:
                header = archive.read(4096)
            if b"Page saved with SingleFile" in header and any(
                line.strip() == source_url for line in header.splitlines()
            ):
                path.replace(destination)
                return
        time.sleep(0.25)

    raise TimeoutError(f"SingleFile не сохранил страницу {url} за {SAVE_TIMEOUT} с")
