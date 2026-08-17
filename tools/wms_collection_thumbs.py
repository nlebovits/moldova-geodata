#!/usr/bin/env python3
"""Give each WMS reference collection a thumbnail that shows something.

These eight collections have no data and no style, so the chiitiler path that
renders the other 67 cannot touch them. Their thumbnails were fetched with a
single GetMap call over the whole country, and `wms_maps` came back a uniformly
white 3,906-byte PNG. Every validator passed it: a blank image is a valid PNG,
and PTL-VIZ-001 asks whether a thumbnail exists, not whether it shows anything.

The repair is to promote one of the collection's own item thumbnails, chosen as
the one with the most visual variation. That is honest — the card then shows a
layer this collection actually lists — and it costs no further requests to a
server that has already proved it answers the same query with a blank image
about half the time.

Run after `translate_wms_items.py`, which is what produces the item thumbnails.

Usage:
    python3 tools/wms_collection_thumbs.py --dry-run
    python3 tools/wms_collection_thumbs.py
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CATALOG = REPO / "catalog"

# Below this, an image is flat enough to read as an empty card at 350 px.
MIN_VARIATION = 3000.0


def variation(path: Path) -> float:
    """Pixel standard deviation. 0 means every pixel is the same colour."""
    result = subprocess.run(
        ["identify", "-format", "%[standard-deviation]", str(path)],
        capture_output=True, text=True,
    )
    try:
        return float(result.stdout.strip().split()[0])
    except (ValueError, IndexError):
        return 0.0


def best_item_thumbnail(collection: Path) -> tuple[Path, str, float] | None:
    """The richest item thumbnail in this collection, with the item's title."""
    best: tuple[Path, str, float] | None = None
    for item_path in sorted((collection / "items").glob("*.json")):
        item = json.loads(item_path.read_text())
        asset = (item.get("assets") or {}).get("thumbnail")
        if not asset:
            continue
        candidate = item_path.parent / asset["href"].lstrip("./")
        if not candidate.is_file():
            continue
        score = variation(candidate)
        if best is None or score > best[2]:
            best = (candidate, item["properties"].get("title", item["id"]), score)
    return best


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    replaced = kept = 0
    for path in sorted(CATALOG.glob("wms_*/collection.json")):
        collection = path.parent
        thumbnail = collection / "thumbnail.png"
        current = variation(thumbnail) if thumbnail.is_file() else 0.0

        if current >= MIN_VARIATION:
            print(f"  {collection.name:20} keep      variation={current:.0f}")
            kept += 1
            continue

        best = best_item_thumbnail(collection)
        if best is None or best[2] < MIN_VARIATION:
            got = f"{best[2]:.0f}" if best else "none"
            print(f"  {collection.name:20} NO SOURCE current={current:.0f} best={got}")
            continue

        source, title, score = best
        print(f"  {collection.name:20} replace   {current:.0f} -> {score:.0f}"
              f"  from {title!r}")
        if args.dry_run:
            continue

        shutil.copy2(source, thumbnail)
        doc = json.loads(path.read_text())
        asset = doc.setdefault("assets", {}).setdefault("thumbnail", {
            "href": "./thumbnail.png", "type": "image/png", "roles": ["thumbnail"],
        })
        asset["title"] = f"Thumbnail for {doc.get('title', collection.name)}"
        # Say which layer the card shows, so a reader is not left to infer that
        # a national collection is represented by one town.
        asset["description"] = (
            f"Rendered from the layer {title!r}, one of this collection's items."
        )
        path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
        replaced += 1

    print(f"\n{replaced} replaced, {kept} kept")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
