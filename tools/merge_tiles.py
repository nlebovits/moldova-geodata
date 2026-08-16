#!/usr/bin/env python3
"""Merge a tiled fetch into one GeoParquet, deduplicated and correctly labelled.

Two corrections happen here, and both matter more than the merge itself.

**Deduplication.** Tiles are bounding boxes around irregular administrative
units, so they overlap heavily: the parcel layer arrives as 11,036,391 rows
that reduce to 5,206,686 distinct features, which is the server's own count to
the row. The count is asserted rather than hoped for, because a silent
shortfall is exactly the failure this whole path exists to avoid.

**CRS.** The tiles are read from GeoJSON, and GeoJSON is defined as WGS84, so
DuckDB labels the geometry `EPSG:4326`. The coordinates are nothing of the
sort: they are MOLDREF99 / Moldova TM eastings and northings in metres,
running to six figures. Shipping that label would tell every downstream client
that metres are degrees. The geometry is relabelled, never reprojected.

Usage:
    python3 tools/merge_tiles.py --tiles staging/tiles/terenuri \\
        --out staging/cadastru_data/cadastru_data_terenuri \\
        --key id --expect 5206686
"""

from __future__ import annotations

import argparse
from pathlib import Path

import re
import urllib.parse
import urllib.request

import duckdb

SOURCE_CRS = "EPSG:4026"
MATCHED = re.compile(rb'numberMatched="(\d+)"')


def server_counts(layer: str) -> tuple[int | None, int | None]:
    """The layer's total count, and the count any bounding box can reach.

    These differ, and the difference is the point. A bbox query never returns a
    feature with no geometry, so a tiled fetch is complete when it matches the
    reachable count rather than the total. maps:lm17_line_fence reports 2,020,593
    features and 2,019,954 inside a box spanning -1,000,000 to 2,000,000: the
    639 missing carry no location.
    """
    workspace = layer.split(":")[0]
    base = f"https://geodata.gov.md/geoserver/{workspace}/wfs"

    def ask(bbox: str | None) -> int | None:
        params = {
            "service": "WFS",
            "version": "2.0.0",
            "request": "GetFeature",
            "typeNames": layer,
            "resultType": "hits",
        }
        if bbox:
            params["bbox"] = bbox
        try:
            url = f"{base}?{urllib.parse.urlencode(params)}"
            with urllib.request.urlopen(url, timeout=180) as response:
                match = MATCHED.search(response.read())
        except OSError:
            return None
        return int(match.group(1)) if match else None

    return ask(None), ask("-1000000,-1000000,2000000,2000000")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tiles", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--name", help="output file stem; defaults to the directory name")
    parser.add_argument("--key", default="id", help="column that identifies a feature")
    parser.add_argument("--expect", type=int, help="required distinct count")
    parser.add_argument(
        "--layer",
        help="workspace:layer to verify against; the tool asks the server for both counts",
    )
    args = parser.parse_args()

    tiles = sorted(args.tiles.glob("*.parquet"))
    if not tiles:
        print(f"no tiles under {args.tiles}")
        return 1

    args.out.mkdir(parents=True, exist_ok=True)
    stem = args.name or args.out.name
    target = args.out / f"{stem}.parquet"
    glob = f"{args.tiles}/*.parquet"

    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    try:
        columns = [d[0] for d in con.execute(f"SELECT * FROM read_parquet('{glob}') LIMIT 0").description]
        geometry = "geom" if "geom" in columns else "geometry"
        if args.key not in columns:
            print(f"key column {args.key!r} not in {columns}")
            return 1

        raw, distinct = con.execute(
            f'SELECT count(*), count(DISTINCT "{args.key}") FROM read_parquet(\'{glob}\')'
        ).fetchone()
        print(f"{len(tiles)} tiles: {raw:,} rows, {distinct:,} distinct by {args.key}")

        expected = args.expect
        if args.layer:
            total, reachable = server_counts(args.layer)
            if reachable is not None:
                expected = reachable
                gap = (total - reachable) if total is not None else 0
                print(f"server: {total:,} total, {reachable:,} reachable by bbox"
                      + (f", {gap:,} with no geometry" if gap else ""))

        if expected and distinct != expected:
            shortfall = expected - distinct
            # A bbox-tiled fetch cannot reach a feature with no geometry, so
            # some layers legitimately fall short of the server's unfiltered
            # count. maps:lm17_area_roof_area reports 3,293,478 rows and only
            # 3,293,472 inside a bbox spanning -1,000,000 to 2,000,000. Those
            # six carry no location and no spatial query will ever return them.
            print(f"REFUSING: expected {expected:,} reachable, found {distinct:,}")
            print("  a merge that quietly drops features is worse than no merge")
            return 1

        keep = [c for c in columns if c != geometry]
        select = ", ".join(f'"{c}"' for c in keep)
        con.execute(
            f"""
            COPY (
              SELECT {select},
                     ST_SetCRS({geometry}, 'EPSG:4026') AS geometry
              FROM (
                SELECT *, row_number() OVER (PARTITION BY "{args.key}") AS _rn
                FROM read_parquet('{glob}')
              ) WHERE _rn = 1
            ) TO '{target}' (FORMAT PARQUET, COMPRESSION ZSTD)
            """
        )
        written = con.execute(f"SELECT count(*) FROM read_parquet('{target}')").fetchone()[0]
        size = target.stat().st_size
        print(f"wrote {written:,} rows, {size / 1e6:.1f} MB, geometry relabelled {SOURCE_CRS}")
        return 0
    finally:
        con.close()


if __name__ == "__main__":
    raise SystemExit(main())
