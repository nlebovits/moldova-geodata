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
    """Every base-map Parquet for one geometry group, sorted for determinism.

    Membership is decided by schema, not by name. `lm17_area_delivery10` is
    named like the rest and is not one of them: a single feature carrying
    `comuneid`, `photo_numb`, and `name` rather than the CAD linework schema.
    Merging it in would add three columns populated on one row out of twelve
    million, so every consumer would see them in `table:columns` and wonder.

    The discriminator is `layer_name`, which every genuine base-map layer
    carries and that one does not. It keeps its own collection instead.
    """
    found = []
    for path in sorted(parts.rglob("*.parquet")):
        if f"lm17_{group}_" not in path.parent.name:
            continue
        # Dropped as derivable: roof_outline is the boundary of roof_area,
        # measured at a length-to-perimeter ratio of 1.000. See
        # docs/layer-inventory.json.
        if "roof_outline" in path.parent.name:
            print(f"  skipping {path.parent.name}: derivable from roof_area")
            continue
        connection = duckdb.connect()
        try:
            columns = [
                d[0]
                for d in connection.execute(
                    "SELECT * FROM read_parquet(?) LIMIT 0", [str(path)]
                ).description
            ]
        finally:
            connection.close()
        if "layer_name" in columns:
            found.append(path)
        else:
            print(f"  skipping {path.parent.name}: no layer_name, not base-map linework")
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
    # `filename` is requested only to derive source_layer, and must not reach
    # the output: it holds an absolute path per row, which added roughly 650
    # bytes to every one of six million rows and inflated the line asset from
    # about 1 GB to 3.9 GB.
    probe = connection.execute(
        f"SELECT * FROM read_parquet([{globs}], union_by_name = true, "
        "filename = true) LIMIT 0"
    )
    keep = [d[0] for d in probe.description if d[0] != "filename"]
    select = ", ".join(f'"{c}"' for c in keep)
    connection.execute(
        f"""
        COPY (
            SELECT {select},
                   regexp_extract(filename, 'maps_lm17_[a-z0-9_]+', 0) AS source_layer
            FROM read_parquet([{globs}], union_by_name = true, filename = true)
        ) TO '{out}' (FORMAT PARQUET, COMPRESSION ZSTD);
        """
    )
    rows = connection.execute(f"SELECT count(*) FROM read_parquet('{out}')").fetchone()[0]
    # Read the schema off an empty result rather than DESCRIBE, whose output
    # column names differ between DuckDB versions.
    columns = [
        d[0]
        for d in connection.execute(
            "SELECT * FROM read_parquet(?) LIMIT 0", [str(out)]
        ).description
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
    write_collection(report)
    print(f"\nwrote {DEST.relative_to(REPO)}")
    return 0


PORTOLAN = "https://schemas.portolan-sdi.org/portolan/v0.1.1/schema.json"
LANGUAGE = "https://stac-extensions.github.io/language/v1.0.0/schema.json"
TABLE = "https://stac-extensions.github.io/table/v1.2.0/schema.json"
PROJECTION = "https://stac-extensions.github.io/projection/v2.0.0/schema.json"
SYNCED_AT = "2026-08-16T00:00:00Z"

COLUMN_NOTES = {
    "gid": "Source row identifier, unique within the originating WFS layer and not across layers.",
    "layer": "CAD layer code. The source publishes no code list, so the values are carried undecoded.",
    "z": "Elevation in metres, from the source survey.",
    "medium": "Source-coded medium flag. No code list is published.",
    "layer_name": "Feature class, such as fence, roof_area, or contour_line. This is the column to filter on.",
    "shape_leng": "Length in metres, present on the line layers only.",
    "source_layer": "The WFS layer this row was extracted from, so the merge can be reversed.",
    "geometry": "MOLDREF99 / Moldova TM (EPSG:4026), projected, in metres.",
    "bbox": "Bounding box struct written by the extractor for spatial pruning.",
}


def write_collection(report: dict) -> None:
    """One collection describing all three geometry assets."""
    total = sum(group["rows"] for group in report.values())
    layers = sum(group["files"] for group in report.values())

    assets = {}
    for group, stats in sorted(report.items()):
        assets[f"data-{group}"] = {
            "href": f"./{stats['path']}",
            "type": "application/vnd.apache.parquet",
            "title": f"Base map 2017, {group} geometries, merged from {stats['files']} source layers",
            "roles": ["data"],
            "file:size": stats["bytes"],
        }

    columns = sorted({c for g in report.values() for c in g["columns"]})
    description_en = (
        f"The 2017 national topographic base map, {total:,} features merged from {layers} "
        "WFS layers that the source publishes separately by feature class. Those layers share "
        "one schema and differ only in what they contain, so they are carried here as a single "
        "collection with a `layer_name` column rather than as "
        f"{layers} near-identical collections. Filter on `layer_name` for a feature class, or "
        "on `source_layer` for the exact WFS layer a row came from. Three assets, one per "
        "geometry type. Coordinates are kept in the source system, MOLDREF99 / Moldova TM "
        "(EPSG:4026)."
    ).replace(",", " ", 1)
    doc = {
        "type": "Collection",
        "stac_version": "1.1.0",
        "stac_extensions": [PORTOLAN, LANGUAGE, TABLE, PROJECTION],
        "id": "maps_base_map_2017",
        "title": "Base map 2017",
        "title:ro": "Harta de bază 2017",
        "title:ru": "Базовая карта 2017",
        "title:en": "Base map 2017",
        # English is the canonical language here, because the `maps` workspace
        # publishes English titles. It still needs its own `description:en`:
        # a reader asking for one language by tag should not have to know which
        # language the canonical field happens to be in.
        "description": description_en,
        "description:en": description_en,
        "description:ro": (
            f"Harta topografică națională de bază 2017, {total:,} entități unite din {layers} "
            "straturi WFS publicate separat pe clase de obiecte. Filtrați pe `layer_name` pentru o "
            "clasă de obiecte. Coordonatele sunt păstrate în MOLDREF99 / Moldova TM (EPSG:4026)."
        ),
        "description:ru": (
            f"Национальная топографическая базовая карта 2017 года, {total:,} объектов, "
            f"объединённых из {layers} слоёв WFS, публикуемых по классам объектов. Фильтруйте по "
            "`layer_name`. Координаты сохранены в MOLDREF99 / Moldova TM (EPSG:4026)."
        ),
        "languages": [
            {"code": "ro", "name": "Română"},
            {"code": "ru", "name": "Русский"},
            {"code": "en", "name": "English"},
        ],
        "license": "CC-BY-4.0",
        "updated": SYNCED_AT,
        "proj:epsg": 4026,
        "table:row_count": total,
        "table:columns": [
            {"name": name, "description": COLUMN_NOTES.get(name, "")} for name in columns
        ],
        "extent": {
            "spatial": {"bbox": [[26.6, 45.4, 30.2, 48.5]]},
            "temporal": {"interval": [["2017-01-01T00:00:00Z", None]]},
        },
        "providers": [
            {
                "name": "Agenția Geodezie, Cartografie și Cadastru (AGCC)",
                "roles": ["producer", "licensor"],
                "url": "https://geodata.gov.md/",
            },
            {
                "name": "Source Cooperative",
                "roles": ["host"],
                "url": "https://source.coop/nlebovits/moldova-geodata",
            },
        ],
        "links": [
            {"rel": "root", "href": "../catalog.json", "type": "application/json"},
            {"rel": "parent", "href": "../catalog.json", "type": "application/json"},
            {
                "rel": "via",
                "href": "https://geodata.gov.md/",
                "type": "text/html",
                "title": "geodata.gov.md — geoportalul național (AGCC / Î.S. INGEOCAD)",
            },
        ],
        "assets": assets,
    }
    (DEST / "collection.json").write_text(
        json.dumps(doc, indent=2, ensure_ascii=False) + "\n"
    )
    print(f"  collection.json: {total:,} rows, {len(columns)} columns")


if __name__ == "__main__":
    raise SystemExit(main())
