#!/usr/bin/env python3
"""Retile archives whose maximum zoom is too low to place features precisely.

The archives were built with `gpio pmtiles create`, which runs tippecanoe with
`-zg`. On sparse layers `-zg` guesses a very low maximum zoom: the five
zero-order geodetic points were tiled to zoom 0 only, and 13 archives stopped
at zoom 4 or below. MapLibre overzooms past an archive's last zoom, but each
coordinate stays snapped to that zoom's 4,096-unit grid, so a point tiled at
zoom 0 can be drawn kilometres from where it is.

This re-runs the same tippecanoe options with two additions,
`--smallest-maximum-zoom-guess=13` and `-B` set to the published archive's
maximum zoom. Without `-B` the base zoom follows the new maximum, and
tippecanoe thins points by 2.5x per zoom below it: a 77-point layer kept one
point at zoom 6. Pinning it keeps every zoom up to the old maximum as it was
and adds the deeper zooms with every feature. At zoom 13 the grid step is about 0.8 m on
the ground in Moldova. Layers dense enough for `-zg` to pick a higher zoom
keep it. Layer names and attributes are unchanged, so the styles still match.

The geometry path is the one tools/tile_large.py uses: EPSG:4026 to
OGC:CRS84 in DuckDB with axis order forced to x,y, and ST_MakeValid only where
reprojection broke a ring. The published GeoParquet is not touched.

    python3 tools/retile.py SRC_DIR OUT_DIR [collection ...]

SRC_DIR and OUT_DIR mirror the catalog layout (<group>/<collection>/).
SRC_DIR holds each collection's published GeoParquet. With no collection
named, every collection whose published archive stops below zoom 13 is
retiled, except cadastru/terenuri: at 5.2 million parcels its zoom-11
archive is already 710 MB.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog"
FLOOR = 13
SKIP = {"cadastru/terenuri"}
BASE = "https://data.source.coop/nlebovits/moldova-geodata/"
ATTRIBUTION = '<a href="https://geoparquet.io/" target="_blank">geoparquet-io</a>'


def targets() -> list[str]:
    out = []
    for cpath in sorted(CATALOG.glob("*/*/collection.json")):
        rel = cpath.parent.relative_to(CATALOG).as_posix()
        doc = json.loads(cpath.read_text())
        href = next(lk for lk in doc["links"] if lk["rel"] == "pmtiles")["href"].removeprefix("./")
        if rel not in SKIP and published_maxzoom(f"{BASE}{rel}/{href}") < FLOOR:
            out.append(rel)
    return out


def published_maxzoom(url: str) -> int:
    req = urllib.request.Request(url, headers={"Range": "bytes=0-126"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read(127)[101]


def retile(rel: str, src: Path, out: Path) -> None:
    doc = json.loads((CATALOG / rel / "collection.json").read_text())
    data = next(a for a in doc["assets"].values() if "data" in a.get("roles", []))
    link = next(lk for lk in doc["links"] if lk["rel"] == "pmtiles")
    parquet = src / rel / data["href"].removeprefix("./")
    target = out / rel / link["href"].removeprefix("./")
    layer = link["pmtiles:layers"][0]
    target.parent.mkdir(parents=True, exist_ok=True)
    base_zoom = published_maxzoom(f"{BASE}{rel}/{link['href'].removeprefix('./')}")
    with tempfile.TemporaryDirectory() as work:
        seq = Path(work) / "features.geojsonl"
        con = duckdb.connect()
        con.execute("INSTALL spatial; LOAD spatial; SET geometry_always_xy = true;")
        cols = [r[0] for r in con.execute(f"DESCRIBE SELECT * FROM read_parquet('{parquet}')").fetchall()]
        drop = [c for c in ("bbox",) if c in cols]
        exclude = f" EXCLUDE ({', '.join(drop)})" if drop else ""
        con.execute(f"""
            COPY (
              SELECT *{exclude} REPLACE (
                CASE WHEN ST_IsValid(ST_Transform(geometry, 'EPSG:4026', 'OGC:CRS84'))
                     THEN ST_Transform(geometry, 'EPSG:4026', 'OGC:CRS84')
                     ELSE ST_MakeValid(ST_Transform(geometry, 'EPSG:4026', 'OGC:CRS84'))
                END AS geometry)
              FROM read_parquet('{parquet}')
            ) TO '{seq}' (FORMAT GDAL, DRIVER 'GeoJSONSeq', SRS 'OGC:CRS84')
        """)
        con.close()
        subprocess.run(
            ["tippecanoe", "-P", "-q", "--force", "-o", str(target), "-l", layer,
             f"--attribution={ATTRIBUTION}", "-zg", f"--smallest-maximum-zoom-guess={FLOOR}", f"-B{base_zoom}",
             "--simplify-only-low-zooms", "--no-simplification-of-shared-nodes",
             "--no-tile-size-limit", "--drop-densest-as-needed", str(seq)],
            check=True,
        )
    head = target.read_bytes()[:127]
    print(f"{rel}\tz{head[100]}-{head[101]}\t{target.stat().st_size}")


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    for rel in sys.argv[3:] or targets():
        retile(rel, src, out)


if __name__ == "__main__":
    main()
