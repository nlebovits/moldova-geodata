#!/usr/bin/env python3
"""Recompute each collection's spatial extent from its own geometry.

Three collections carried a bbox with latitude and longitude interleaved,
because it was derived through `ST_Transform(..., 'EPSG:4326')` and DuckDB
honours the authority axis order for that code. cadastru_data_cladiri claimed
an extent of 25.87, 25.94, 48.13, 48.49 for a country that lies within
26.6, 45.4, 30.2, 48.5.

A wrong extent is not cosmetic: STAC clients filter on it, so a collection with
a bad bbox is invisible to a spatial search that should find it.

Every extent is recomputed here rather than only the three known-bad ones,
because the same transform was used in more than one place and trusting a
survey to have found every instance is how the first three survived.

Usage:
    python3 tools/fix_bboxes.py
    python3 tools/fix_bboxes.py --dry-run
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import duckdb

REPO = Path(__file__).resolve().parent.parent
STAGING = REPO / "staging"

# Moldova plus a generous margin. Anything outside this is wrong, not merely
# surprising.
SANE = (24.0, 43.0, 33.0, 50.0)


def extent(parquet: Path) -> list[float] | None:
    connection = duckdb.connect()
    connection.execute("INSTALL spatial; LOAD spatial;")
    # Without this DuckDB returns (latitude, longitude), which is the bug.
    connection.execute("SET geometry_always_xy = true;")
    try:
        row = connection.execute(
            """
            SELECT min(ST_XMin(g)), min(ST_YMin(g)), max(ST_XMax(g)), max(ST_YMax(g))
            FROM (SELECT ST_Transform(geometry, 'EPSG:4026', 'OGC:CRS84') AS g
                  FROM read_parquet(?))
            """,
            [str(parquet)],
        ).fetchone()
    except duckdb.Error:
        return None
    finally:
        connection.close()
    return [round(v, 6) for v in row] if row and row[0] is not None else None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    fixed = checked = outside = 0
    for doc_path in sorted(STAGING.rglob("collection.json")):
        if ".portolan" in doc_path.parts:
            continue
        parquet = sorted(doc_path.parent.glob("*.parquet"))
        if not parquet:
            continue

        true_bbox = extent(parquet[0])
        if true_bbox is None:
            continue
        checked += 1

        doc = json.loads(doc_path.read_text())
        current = doc.get("extent", {}).get("spatial", {}).get("bbox", [[]])[0]

        if not (SANE[0] <= true_bbox[0] <= SANE[2] and SANE[1] <= true_bbox[1] <= SANE[3]):
            print(f"  {doc_path.parent.name}: computed extent outside Moldova, {true_bbox}")
            outside += 1

        if [round(v, 4) for v in current[:4]] == [round(v, 4) for v in true_bbox]:
            continue

        print(f"  {doc_path.parent.name}")
        print(f"      was {[round(v, 3) for v in current[:4]]}")
        print(f"      now {[round(v, 3) for v in true_bbox]}")
        fixed += 1
        if not args.dry_run:
            doc.setdefault("extent", {}).setdefault("spatial", {})["bbox"] = [true_bbox]
            doc_path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")

    print(f"\n{checked} checked, {fixed} corrected, {outside} still outside Moldova")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
