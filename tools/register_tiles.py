#!/usr/bin/env python3
"""Register PMTiles that were built outside `portolan add`, and give them a thumbnail.

Three collections have tiles the CLI did not make. `portolan add --pmtiles`
aborts on them with a TopologyException, because reprojecting to WGS84 for
tiling turns a handful of valid MOLDREF99 polygons into invalid ones — 5 of
1,838,203 buildings and 111 of 5,206,686 parcels. `tools/tile_large.py` builds
those tiles from a repaired temporary copy instead.

The tiles are then real and correct and completely unknown to the catalog. This
adds what `portolan add` would have: the `visual` asset, the `pmtiles` link
required by web-map-links v1.3.0, a `thumbnail` rendered from the tiles, and
the `style` asset a visual derivative must carry.

The thumbnail is rendered from the PMTiles rather than from the data, which is
the same source `portolan add` uses and keeps it honest about what a reader
will actually see.

Usage:
    python3 tools/register_tiles.py
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
STAGING = REPO / "staging"
CLI = "/home/nissim/Documents/dev/portolan/portolan-cli"

WEB_MAP_LINKS = "https://stac-extensions.github.io/web-map-links/v1.3.0/schema.json"
PMTILES_TYPE = "application/vnd.pmtiles"
STYLE_TYPE = "application/vnd.mapbox.style+json"


def render_thumbnail(pmtiles: Path, out: Path, layer: str) -> bool:
    """A JPEG preview of the tiles, via gpio's own renderer."""
    result = subprocess.run(
        ["uv", "run", "--project", CLI, "gpio", "pmtiles", "thumbnail",
         str(pmtiles), str(out)],
        capture_output=True,
    )
    if out.exists() and out.stat().st_size > 0:
        return True
    print(f"    thumbnail failed: {result.stderr.decode(errors='replace').strip()[-160:]}")
    return False


def register(collection: Path) -> bool:
    doc_path = collection / "collection.json"
    if not doc_path.exists():
        return False
    tiles = sorted(collection.glob("*.pmtiles"))
    if not tiles:
        return False
    tiles = tiles[0]

    doc = json.loads(doc_path.read_text())
    name = collection.name
    changed = False

    assets = doc.setdefault("assets", {})
    visual_key = f"{name}-tiles"
    if visual_key not in assets:
        assets[visual_key] = {
            "href": f"./{tiles.name}",
            "type": PMTILES_TYPE,
            "title": f"PMTiles for {name}",
            "roles": ["visual"],
            "file:size": tiles.stat().st_size,
        }
        changed = True

    # The rel:'pmtiles' link is defined by web-map-links, so the extension has
    # to be declared alongside it. rashid checks the pair, not the link alone.
    extensions = doc.setdefault("stac_extensions", [])
    if WEB_MAP_LINKS not in extensions:
        extensions.append(WEB_MAP_LINKS)
        changed = True

    links = doc.setdefault("links", [])
    if not any(link.get("rel") == "pmtiles" for link in links):
        links.append({
            "rel": "pmtiles",
            "href": f"./{tiles.name}",
            "type": PMTILES_TYPE,
            "pmtiles:layers": [name],
        })
        changed = True

    # A visual derivative must carry a style. Where the extractor already wrote
    # one from the publisher's SLD, register that rather than inventing one.
    style = collection / "styles" / "default.json"
    if style.exists() and "styles/default" not in assets:
        assets["styles/default"] = {
            "href": "./styles/default.json",
            "type": STYLE_TYPE,
            "title": "Default style",
            "roles": ["style"],
            "file:size": style.stat().st_size,
        }
        changed = True

    # Thumbnails come from two places with two extensions: portolan add writes
    # .thumb.jpg, and the chiitiler renderer in the portolan-thumbnails skill
    # writes .thumb.png. Either satisfies PTL-VIZ-001.
    thumb = next(
        (c for c in (collection / f"{name}.thumb.png", collection / f"{name}.thumb.jpg")
         if c.exists()),
        collection / f"{name}.thumb.png",
    )
    thumb_key = f"{visual_key}-thumbnail"
    if not thumb.exists():
        render_thumbnail(tiles, thumb, name)
    if thumb.exists() and thumb_key not in assets:
        assets[thumb_key] = {
            "href": f"./{thumb.name}",
            "type": "image/png" if thumb.suffix == ".png" else "image/jpeg",
            "title": f"Thumbnail for {name}",
            "roles": ["thumbnail"],
            "file:size": thumb.stat().st_size,
        }
        changed = True

    if changed:
        doc_path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
        print(f"  {name}: registered tiles"
              + (", thumbnail" if thumb.exists() else ", NO THUMBNAIL"))
    return changed


def main() -> int:
    done = 0
    for doc in sorted(STAGING.rglob("collection.json")):
        if ".portolan" in doc.parts:
            continue
        if register(doc.parent):
            done += 1
    print(f"\n{done} collection(s) updated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
