#!/usr/bin/env python3
"""Fetch the 5.2M parcel layer directly from WFS, one administrative unit at a time.

This exists because every path through the extractor is closed for this one
layer, and only for this one layer. Everything else in the catalog was
extracted with `portolan extract wfs`.

* Paging fails. The server does not reject deep `startIndex` values, it slows
  down: 25,000 features return in 3.4 s at offset 0 and 105 s at offset
  4,000,000, until a request exceeds the gateway timeout and returns HTTP 504.
* `--auto-tile` never engages, because its probe looks for a rejection that
  never comes (portolan-cli#765).
* `--bbox` is accepted and silently ignored, so the manual workaround returns
  the whole country (portolan-cli#769).

Server-side bbox filtering does work, with one catch: WFS 2.0.0 mandates
(y, x) axis order for a URN-form CRS, and this layer declares
`urn:ogc:def:crs:EPSG::4026`. In x,y order a whole raion returns zero
features; in y,x order the same box returns 315,002. That single detail is why
this file is short.

Each raion is requested with a shallow offset, so no request ever reaches the
depth that times out. A dense raion is split into quadrants. Output is one
GeoParquet per tile, deduplicated on merge because bounding boxes of irregular
shapes overlap at their edges.

Usage:
    python3 tools/fetch_parcels.py --plan
    python3 tools/fetch_parcels.py
"""

from __future__ import annotations

import argparse
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import duckdb

REPO = Path(__file__).resolve().parent.parent
BBOXES = REPO / "staging" / "uat2_bboxes.json"
OUT = REPO / "staging" / "parcels_tiles"
LAYER = "cadastru_data:terenuri"
BASE = "https://geodata.gov.md/geoserver/cadastru_data/wfs"

PAGE = 25_000
SPLIT_ABOVE = 150_000
MAX_DEPTH = 3
TIMEOUT = 300
ATTEMPTS = 4

MATCHED = re.compile(rb'numberMatched="(\d+)"')


def bbox_param(bbox: list[float]) -> str:
    """A bbox in the axis order this server actually honours.

    WFS 2.0.0 with a URN-form CRS takes (y, x). Passing (x, y) returns zero
    features and no error, which is how this went unnoticed for so long.
    """
    minx, miny, maxx, maxy = bbox
    return f"{miny:.3f},{minx:.3f},{maxy:.3f},{maxx:.3f}"


def request(params: dict) -> bytes | None:
    query = urllib.parse.urlencode(params)
    for attempt in range(1, ATTEMPTS + 1):
        try:
            with urllib.request.urlopen(f"{BASE}?{query}", timeout=TIMEOUT) as response:
                return response.read()
        except (urllib.error.HTTPError, urllib.error.URLError, OSError) as exc:
            if attempt == ATTEMPTS:
                print(f"      giving up after {ATTEMPTS} attempts: {exc}")
                return None
            time.sleep(2 * attempt)
    return None


def hits(bbox: list[float]) -> int | None:
    body = request(
        {
            "service": "WFS",
            "version": "2.0.0",
            "request": "GetFeature",
            "typeNames": LAYER,
            "resultType": "hits",
            "bbox": bbox_param(bbox),
        }
    )
    if body is None:
        return None
    match = MATCHED.search(body)
    return int(match.group(1)) if match else None


def quadrants(bbox: list[float]) -> list[list[float]]:
    west, south, east, north = bbox
    mx, my = (west + east) / 2, (south + north) / 2
    return [
        [west, south, mx, my],
        [mx, south, east, my],
        [west, my, mx, north],
        [mx, my, east, north],
    ]


def plan(units: list[dict], depth: int = 0) -> list[tuple[str, list[float], int]]:
    tiles: list[tuple[str, list[float], int]] = []
    for unit in units:
        name, bbox = unit["name"], unit["bbox"]
        count = hits(bbox)
        if count is None:
            print(f"  {name}: no answer, keeping whole")
            tiles.append((name, bbox, -1))
        elif count == 0:
            continue
        elif count > SPLIT_ABOVE and depth < MAX_DEPTH:
            print(f"  {name}: {count:,}, splitting")
            tiles.extend(
                plan(
                    [{"name": f"{name}-q{i}", "bbox": q} for i, q in enumerate(quadrants(bbox))],
                    depth + 1,
                )
            )
        else:
            tiles.append((name, bbox, count))
    return tiles


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def fetch_tile(name: str, bbox: list[float], expected: int, path: Path) -> int:
    """Page one tile into GeoJSON chunks and write a single GeoParquet."""
    chunks = []
    offset = 0
    while True:
        body = request(
            {
                "service": "WFS",
                "version": "2.0.0",
                "request": "GetFeature",
                "typeNames": LAYER,
                "count": PAGE,
                "startIndex": offset,
                "bbox": bbox_param(bbox),
                "outputFormat": "application/json",
            }
        )
        if body is None:
            return -1
        page = json.loads(body)
        features = page.get("features", [])
        if not features:
            break
        chunks.append(features)
        offset += len(features)
        if len(features) < PAGE:
            break

    features = [f for chunk in chunks for f in chunk]
    if not features:
        return 0

    raw = path.with_suffix(".geojson")
    raw.write_text(
        json.dumps({"type": "FeatureCollection", "features": features}, ensure_ascii=False)
    )

    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    try:
        con.execute(
            f"COPY (SELECT * FROM ST_Read('{raw}')) TO '{path}' (FORMAT PARQUET, COMPRESSION ZSTD)"
        )
    finally:
        con.close()
    raw.unlink()
    return len(features)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", action="store_true", help="plan tiles and stop")
    args = parser.parse_args()

    units = json.loads(BBOXES.read_text())
    print(f"planning over {len(units)} administrative units")
    tiles = plan(units)
    expected = sum(c for _, _, c in tiles if c > 0)
    print(f"\n{len(tiles)} tile(s), {expected:,} features (layer reports 5,206,686)")

    if args.plan:
        return 0

    OUT.mkdir(parents=True, exist_ok=True)
    written = failed = 0
    for index, (name, bbox, count) in enumerate(tiles, 1):
        path = OUT / f"{slug(name)}.parquet"
        if path.exists():
            written += 1
            continue
        print(f"[{index}/{len(tiles)}] {name} ({count:,})", flush=True)
        got = fetch_tile(name, bbox, count, path)
        if got < 0:
            failed += 1
            print("      FAILED")
        else:
            written += 1
            if count > 0 and got != count:
                print(f"      note: expected {count:,}, got {got:,}")

    print(f"\ntiles written: {written}, failed: {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
