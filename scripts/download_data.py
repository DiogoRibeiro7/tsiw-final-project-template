"""Downloads the data from the sources listed in data/sources.toml to data/raw/.

The data never goes into the repository. This script is the only way to get it,
and it checks the SHA-256 of each file when the value is given.

Usage: python scripts/download_data.py
"""

from __future__ import annotations

import hashlib
import sys
import tomllib
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "data" / "sources.toml"
DESTINATION = ROOT / "data" / "raw"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def download(source: dict) -> None:
    file = DESTINATION / source["file"]
    if file.exists():
        print(f"{source['name']}: already there, not downloading again.")
    else:
        print(f"{source['name']}: downloading from {source['url']}")
        urllib.request.urlretrieve(source["url"], file)
    expected = source.get("sha256")
    actual = sha256(file)
    if expected and actual != expected:
        sys.exit(f"{source['name']}: the SHA-256 does not match. Delete {file} and try again.")
    if not expected:
        print(f'{source["name"]}: add sha256 = "{actual}" to data/sources.toml.')
    print(f"{source['name']}: license {source['license']}.")


def main() -> None:
    with SOURCES.open("rb") as f:
        sources = tomllib.load(f).get("source", [])
    if not sources:
        print("There are no sources in data/sources.toml. Add one [[source]] entry per dataset.")
        return
    DESTINATION.mkdir(parents=True, exist_ok=True)
    for source in sources:
        download(source)


if __name__ == "__main__":
    main()
