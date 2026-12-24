"""Подготовить закреплённую модель camoucore до запуска под обычным пользователем."""

from pathlib import Path
from urllib.request import urlretrieve

from camoucore.fpgen_model import PIN, ensure_fpgen_model

if __name__ == "__main__":
    archive = Path(__file__).with_name("model.zip")
    if not archive.exists():
        archive = Path("/tmp/model.zip")
        urlretrieve(PIN["url"].replace(PIN["tag"], PIN["tag"].replace("/", "%2F")), archive)
    ensure_fpgen_model(archive=archive)
