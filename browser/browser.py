"""Поддерживает графический сеанс Camoucat и публикует его для Playwright."""

import asyncio
import signal
from pathlib import Path
from urllib.parse import urlsplit

from camoucat.async_api import AsyncCamoucat


ENDPOINT_PATH = Path("/run/playwright/endpoint")
PLAYWRIGHT_PORT = 8765


async def main() -> None:
    """Держать постоянный контекст открытым до сигнала или закрытия окна."""
    stopped = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGTERM, signal.SIGINT):
        loop.add_signal_handler(sig, stopped.set)

    ENDPOINT_PATH.unlink(missing_ok=True)
    async with AsyncCamoucat(
        headless=False,
        telemetry=False,
        persistent_context=True,
        user_data_dir=str(Path.home() / "profile" / "default"),
        passthrough=True,
        addons=["/opt/singlefile"],
        firefox_user_prefs={
            "browser.download.folderList": 2,
            "browser.download.dir": str(Path.home() / "snapshots"),
            "browser.download.useDownloadDir": True,
        },
        no_viewport=True,
        timeout=35000,
        handle_sigint=False,
        handle_sigterm=False,
    ) as context:
        context.on("close", lambda *_: stopped.set())
        browser = context.browser
        if browser is None:
            raise RuntimeError("Playwright не вернул Browser для постоянного контекста")
        if stopped.is_set():
            return
        if not context.pages:
            await context.new_page()
        binding = await browser.bind("Camoucat", host="0.0.0.0", port=PLAYWRIGHT_PORT)
        path = urlsplit(binding["endpoint"]).path
        if not path or path == "/":
            raise RuntimeError("Playwright не вернул путь WebSocket")
        temporary = ENDPOINT_PATH.with_suffix(".tmp")
        temporary.write_text(f"ws://browser:{PLAYWRIGHT_PORT}{path}\n", encoding="utf-8")
        temporary.replace(ENDPOINT_PATH)
        print("Camoucat готов к подключению по Playwright WebSocket")
        try:
            await stopped.wait()
        finally:
            ENDPOINT_PATH.unlink(missing_ok=True)


if __name__ == "__main__":
    asyncio.run(main())
