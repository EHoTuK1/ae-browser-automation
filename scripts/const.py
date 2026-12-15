from os import getenv

BROWSER_BIN_PATH = getenv(
    "AE_BROWSER_BIN_PATH",
    r"C:\ProgramData\Universal\IntegrationPlatform\drivers\chrome_new\chrome-win64\chrome.exe",
)
BROWSER_START_TIMEOUT = int(getenv("AE_BROWSER_START_TIMEOUT", "30"))
