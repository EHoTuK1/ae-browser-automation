from pydoll.sync import Chrome, ChromiumOptions

from scripts.const import BROWSER_BIN_PATH


def main() -> None:
    options = ChromiumOptions()
    options.binary_location = BROWSER_BIN_PATH
    options.headless = True

    with Chrome(options=options) as browser:
        tab = browser.start()
        tab.go_to("data:text/html,<title>Pydoll Chromium OK</title>")
        print(f"{browser.get_version()['product']} | {tab.title()}")


if __name__ == "__main__":
    main()
