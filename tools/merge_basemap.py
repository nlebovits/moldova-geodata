#!/usr/bin/env python3
"""Merge the 90 `lm17_*` layers into one Base map 2017 collection.

The source publishes the 2017 topographic base map as 90 WFS layers: veranda,
chimney edge, brick wall, roof outline, and so on. They share the schema
`gid, layer, z, medium, layer_name` and differ only by feature class, which is
how GeoServer publishes a CAD drawing rather than how the data is modelled.
Carried straight through, they would be 90 collections, 90 thumbnails, and 90
agent guides for one base map, and a reader looking for buildings would have to
know that "roof outline" is where they live.

Merged, they are one collection with a `layer_name` column, which is the
question a reader actually asks: show me the fences, or show me everything
here.

Grouped by geometry rather than partitioned. The Portolan partition extension
requires the path structure to reflect spatial extent so a reader can prune
files without reading metadata, and `layer_name` is thematic, not spatial.
Partitioning on it would misuse the extension. Three assets, one per geometry
type, each with a single uniform schema, is the honest shape:

    base-map-2017/
      base_map_2017_line.parquet     66 source layers
      base_map_2017_point.parquet    17 source layers
      base_map_2017_area.parquet      7 source layers

Every row keeps `source_layer`, the WFS layer it came from, so the merge is
reversible and a reader can always get back to the source.

Usage:
    python3 tools/merge_basemap.py --parts staging/maps_parts
    python3 tools/merge_basemap.py --parts <dir> --dry-run
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

import duckdb

REPO = Path(__file__).resolve().parent.parent
DEST = REPO / "staging" / "maps_merged" / "maps_base_map_2017"

GEOMETRY_GROUPS = {
    "line": "MultiLineString",
    "point": "MultiPoint",
    "area": "MultiPolygon",
}


def sources(parts: Path, group: str) -> list[Path]:
    """Every extracted Parquet for one geometry group, sorted for determinism."""
    found = []
    for path in sorted(parts.rglob("*.parquet")):
        name = path.parent.name
        if f"lm17_{group}_" in name:
            found.append(path)
    return found


def merge_group(group: str, files: list[Path], out: Path) -> dict:
    """Union one geometry group into a single GeoParquet.

    `union_by_name` because the line layers carry `shape_leng` and the others
    do not. A missing column becomes null rather than dropping the layer or
    forcing a schema nobody has.
    """
    connection = duckdb.connect()
    connection.execute("INSTALL spatial; LOAD spatial;")
    globs = ", ".join(f"'{p}'" for p in files)
    connection.execute(
        f"""
        COPY (
            SELECT *, regexp_extract(filename, 'maps_lm17_[a-z0-9_]+', 0) AS source_layer
            FROM read_parquet([{globs}], union_by_name = true, filename = true)
        ) TO '{out}' (FORMAT PARQUET, COMPRESSION ZSTD);
        """
    )
    rows = connection.execute(f"SELECT count(*) FROM read_parquet('{out}')").fetchone()[0]
    columns = [
        r[0]
        for r in connection.execute(
            f"SELECT name FROM (DESCRIBE SELECT * FROM read_parquet('{out}'))"
        ).fetchall()
    ]
    connection.close()
    return {"rows": rows, "columns": columns, "files": len(files)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parts", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    plan = {group: sources(args.parts, group) for group in GEOMETRY_GROUPS}
    for group, files in plan.items():
        print(f"{group:<8} {len(files):>3} source layer(s)")
    if not any(plan.values()):
        print(f"\nnothing to merge under {args.parts}")
        return 1

    if args.dry_run:
        return 0

    DEST.mkdir(parents=True, exist_ok=True)
    report = {}
    for group, files in plan.items():
        if not files:
            continue
        out = DEST / f"base_map_2017_{group}.parquet"
        stats = merge_group(group, files, out)
        size = out.stat().st_size
        report[group] = {**stats, "bytes": size, "path": out.name}
        print(
            f"  {group:<6} {stats['rows']:>10,} rows  "
            f"{size / 1e6:>8.1f} MB  from {stats['files']} layers"
        )

    (DEST / "merge-report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    )
    print(f"\nwrote {DEST.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
