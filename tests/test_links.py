#!/usr/bin/env python3
"""Every relative link and asset href resolves to a file that exists.

This catches the most common hand-edit mistake: adding a child link before the
directory it points at exists. Dependency-free and offline, so it runs in
milliseconds on a clean checkout.

Run: python3 tests/test_links.py
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from publish import load_config  # noqa: E402

config = load_config()
BASE = ROOT / config["publish_dir"]

errors: list[str] = []


def is_remote(href: str) -> bool:
    return "://" in href or href.startswith(("#", "mailto:"))


def stac_documents() -> list[Path]:
    """Every STAC object under the published directory."""
    out = []
    for path in sorted(BASE.rglob("*.json")):
        if any(part.startswith(".") for part in path.relative_to(BASE).parts):
            continue
        if path.name.endswith(".style.json") or "styles" in path.parts:
            continue
        try:
            doc = json.loads(path.read_text())
        except json.JSONDecodeError as exc:
            errors.append(f"{path.relative_to(ROOT)}: invalid JSON ({exc})")
            continue
        if isinstance(doc, dict) and doc.get("type") in {
            "Catalog", "Collection", "Feature"
        }:
            out.append(path)
    return out


documents = stac_documents()
# Data files live in staging/ and are uploaded separately, so they are absent
# from a fresh clone by design: .gitignore keeps GeoParquet, PMTiles, and
# thumbnails out of git. With CI_LIGHT=1 those suffixes are exempted and
# nothing else is; every structural link is still checked in both modes, and
# the number skipped is printed so the exemption stays visible.
CI_LIGHT = os.environ.get("CI_LIGHT") == "1"
DATA_SUFFIXES = (".parquet", ".pmtiles", ".thumb.jpg", ".thumb.png", ".tif", ".copc.laz")


def is_data_asset(href: str) -> bool:
    return href.endswith(DATA_SUFFIXES)


checked = 0
skipped = 0

for path in documents:
    doc = json.loads(path.read_text())
    rel_path = path.relative_to(ROOT)

    for link in doc.get("links", []):
        href = link.get("href", "")
        if not href or is_remote(href):
            continue
        if CI_LIGHT and is_data_asset(href):
            skipped += 1
            continue
        checked += 1
        if not (path.parent / href).resolve().exists():
            errors.append(
                f"{rel_path}: rel:{link.get('rel')} -> {href} does not exist"
            )

    for key, asset in (doc.get("assets") or {}).items():
        href = asset.get("href", "")
        if not href or is_remote(href):
            continue
        if CI_LIGHT and is_data_asset(href):
            skipped += 1
            continue
        checked += 1
        if not (path.parent / href).resolve().exists():
            errors.append(f"{rel_path}: asset {key} -> {href} does not exist")

if errors:
    print("\n".join(f"error  {e}" for e in errors))
    raise SystemExit(1)

print(f"OK: {checked} relative href(s) across {len(documents)} object(s)")
if skipped:
    print(f"note: {skipped} data href(s) skipped under CI_LIGHT=1.")
    print("      Run without CI_LIGHT locally to check them against the files.")
