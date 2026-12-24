"""Установка проверенной сборки Camoucat внутри образа."""

import hashlib
import shutil
import tempfile
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile


def install(name: str, url: str, checksum: str, destination: str) -> None:
    """Распаковать локальный или скачанный архив после проверки SHA-256."""
    archive = Path(__file__).with_name(name)
    with tempfile.TemporaryDirectory() as temp:
        if not archive.is_file():
            archive = Path(temp, name)
            with urlopen(url, timeout=180) as source, archive.open("wb") as target:
                shutil.copyfileobj(source, target)
        with archive.open("rb") as source:
            if hashlib.file_digest(source, "sha256").hexdigest() != checksum:
                raise ValueError(f"Контрольная сумма {name} не совпадает")
        with ZipFile(archive) as package:
            package.extractall(destination)
            for item in package.infolist():
                if item.external_attr >> 16 & 0o111 and not item.is_dir():
                    Path(destination, item.filename).chmod(0o755)


if __name__ == "__main__":
    install(
        "camoucat.zip",
        "https://github.com/daijro/camoucat/releases/download/v159.0-beta.48/camoucat-159.0-beta.48-lin.x86_64.zip",
        "712e6b1c7485e040ac12b37444730c59623b79276260b99bb7c77295ac6d170b",
        "/opt/camoucat",
    )
