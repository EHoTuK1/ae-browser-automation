import json
from os import getenv
from pathlib import Path

from pydoll.sync import ChromiumOptions

from const import BROWSER_BIN_PATH, BROWSER_START_TIMEOUT

PROJECT_DIR = Path(__file__).resolve().parents[1]
PROFILE_DIR = Path(getenv("AE_PROFILE_DIR", str(PROJECT_DIR / ".chromium-profile"))).resolve()
NAVIGATION_TIMEOUT = int(getenv("AE_NAVIGATION_TIMEOUT", "90"))


def create_browser_options() -> ChromiumOptions:
    chrome_version = '158.0.8127.107'
    now = 1796382675.489222
    installed = now - (187 * 24 * 60 * 60)   # 187 дней назад
    last_used = now - (2 * 60 * 60)         # 2 часа назад

    options = ChromiumOptions()
    options.binary_location = BROWSER_BIN_PATH
    options.headless = False
    options.start_timeout = BROWSER_START_TIMEOUT
    options.webrtc_leak_protection = True 
    options.add_argument('--window-size=1920,1080')
    options.add_argument('--window-position=0,0')
    options.add_argument('--lang=ru-RU')
    options.add_argument(f"--user-data-dir={PROFILE_DIR}")
    angle_backend = getenv("AE_CHROMIUM_ANGLE")
    if angle_backend:
        options.add_argument("--use-gl=angle")
        options.add_argument(f"--use-angle={angle_backend}")

    options.browser_preferences = {
        'profile': {
            'created_by_version': chrome_version,
            'creation_time': str(installed),
            'last_engagement_time': str(last_used),
            'exit_type': 'Normal',
            'name': 'Person 1',
            'default_content_setting_values': {
                'cookies': 1, 'images': 1, 'javascript': 1,
                'notifications': 2, 'geolocation': 0, 'media_stream': 0,
            },
        },
        'extensions': {'last_chrome_version': chrome_version},
        'intl': {'selected_languages': 'en-US,en'},
        'spellcheck': {'dictionaries': ['en-US']},
        'session': {'restore_on_startup': 1, 'startup_urls': ['https://www.google.com']},
        'homepage': 'https://www.google.com',
        'safebrowsing': {'enabled': True},
        'autofill': {'enabled': True},
        'search': {'suggest_enabled': True},
        'dns_prefetching': {'enabled': True},
        'enable_do_not_track': False,
        'webrtc': {'ip_handling_policy': 'default', 'multiple_routes_enabled': True},
    }
    options.set_accept_languages('ru-RU,ru,en-US,en')
    return options


def prepare_profile() -> None:
    preferences = PROFILE_DIR / "Default" / "Preferences"
    preferences.parent.mkdir(parents=True, exist_ok=True)
    try:
        with preferences.open("x", encoding="utf-8") as file:
            json.dump(
                {"profile": {"name": "Основной пользователь", "using_default_name": False}},
                file,
            )
    except FileExistsError:
        pass
