#!/usr/bin/env python3
"""Download crop recommendation dataset and record manifest."""

from __future__ import annotations

import hashlib
import json
import sys
import urllib.request
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "datasets" / "raw"
OUTPUT_FILE = RAW_DIR / "Crop_recommendation.csv"
MANIFEST_FILE = RAW_DIR / "manifest.json"

DEFAULT_URL = (
    "https://raw.githubusercontent.com/Gladiator07/Harvestify/master/"
    "Data-processed/crop_recommendation.csv"
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url: str = DEFAULT_URL) -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Downloading from {url}...")
    urllib.request.urlretrieve(url, OUTPUT_FILE)
    if OUTPUT_FILE.stat().st_size < 1000:
        raise RuntimeError("Download failed or file too small")
    checksum = sha256_file(OUTPUT_FILE)
    manifest = {
        "source_url": url,
        "filename": OUTPUT_FILE.name,
        "sha256": checksum,
        "size_bytes": OUTPUT_FILE.stat().st_size,
    }
    MANIFEST_FILE.write_text(json.dumps(manifest, indent=2))
    print(f"Saved {OUTPUT_FILE} ({manifest['size_bytes']} bytes)")
    print(f"SHA256: {checksum}")


if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_URL
    download(url)
