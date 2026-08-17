#!/usr/bin/env python3
"""Build PMTiles for collections whose geometry breaks under reprojection.

`portolan add --pmtiles` aborts on the two largest cadastral collections with

    TopologyException: unable to assign free hole to a shell at 28.190009 45.800508

The coordinates in that message are the clue: they are WGS84, and this
catalog's data is MOLDREF99 metres. Tiling reprojects to Web Mercator by way of
WGS84, and the reprojection is what creates the invalid ring.

Measured on the building layer: **zero** invalid geometries in EPSG:4026, and
**five** after transforming to EPSG:4326. Five polygons out of 1,838,203 abort
a job that would otherwise take twenty minutes.

So the repair belongs in the tiling path and nowhere else. This writes a
temporary WGS84 copy with `ST_MakeValid` applied, tiles that, and keeps the
copy out of the catalog. The published GeoParquet stays exactly as the source
served it, because the source is not the thing that is broken.

Usage:
    python3 tools/tile_large.py --collection staging/cadastru_data/cadastru_data_cladiri
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

import duckdb

CLI = "/home/nissim/Documents/dev/portolan/portolan-cli"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collection", type=Path, required=True)
    args = parser.parse_args()

    source = sorted(args.collection.glob("*.parquet"))
    if not source:
        print(f"no parquet in {args.collection}")
        return 1
    source = source[0]
    target = args.collection / f"{args.collection.name}.pmtiles"

    # OGC:CRS84, never EPSG:4326. DuckDB honours the authority axis order, so
    # ST_Transform to EPSG:4326 returns (latitude, longitude): a Chisinau point
    # comes back as POINT (47.23 28.51). Tiles, GeoJSON, and every web map want
    # longitude first, and the swap is silent — it produced PMTiles that placed
    # Moldova off the coast of Kuwait. OGC:CRS84 is the same datum in the order
    # everything downstream expects.
    with tempfile.TemporaryDirectory() as work:
        repaired = Path(work) / "wgs84_valid.parquet"

        connection = duckdb.connect()
        connection.execute("INSTALL spatial; LOAD spatial;")
        # What geoparquet-io sets on every connection it opens. DuckDB 1.5
        # honours authority axis order, so without this a transform naming
        # EPSG:4326 returns (latitude, longitude). Belt and braces: the target
        # below is OGC:CRS84 as well.
        connection.execute("SET geometry_always_xy = true;")
        try:
            broken = connection.execute(
                f"""
                SELECT count(*) FROM (
                  SELECT ST_Transform(geometry, 'EPSG:4026', 'OGC:CRS84') AS g
                  FROM read_parquet('{source}')
                ) WHERE NOT ST_IsValid(g)
                """
            ).fetchone()[0]
            print(f"{source.name}: {broken} geometry(ies) invalid after reprojection")

            # ST_MakeValid only where needed, so the untouched majority keeps
            # its exact vertices rather than being rebuilt wholesale.
            connection.execute(
                f"""
                COPY (
                  SELECT * REPLACE (
                    CASE WHEN ST_IsValid(ST_Transform(geometry, 'EPSG:4026', 'OGC:CRS84'))
                         THEN ST_Transform(geometry, 'EPSG:4026', 'OGC:CRS84')
                         ELSE ST_MakeValid(ST_Transform(geometry, 'EPSG:4026', 'OGC:CRS84'))
                    END AS geometry
                  )
                  FROM read_parquet('{source}')
                ) TO '{repaired}' (FORMAT PARQUET, COMPRESSION ZSTD)
                """
            )
        finally:
            connection.close()

        print(f"tiling {repaired.stat().st_size / 1e6:.0f} MB of repaired WGS84 geometry")
        result = subprocess.run(
            ["uv", "run", "--project", CLI, "gpio", "pmtiles", "create",
             str(repaired), str(target)],
            capture_output=True,
        )
        if not target.exists():
            tail = result.stderr.decode(errors="replace").strip().splitlines()[-3:]
            print("FAILED:\n  " + "\n  ".join(tail))
            return 1

    print(f"wrote {target.name}, {target.stat().st_size / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
