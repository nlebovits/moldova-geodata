#!/usr/bin/env python3
"""Replace the text every collection guide repeats with links to where it lives once.

The catalog grader found about 30 collection AGENTS.md files that were 90%
or more identical. Three passages account for it, each copied into 58 guides
by tools/write_agents.py with only the file URL changed:

* "Spatial filtering": the bbox-then-predicate pattern and its measured
  3-7x speed-up. The catalog guide has the same section.
* "Related collections": the cadastru/uat2 join. The catalog guide's "Joins"
  section has the same query.
* "Rows carrying geometry. Some layers hold null geometries": true of one
  collection. The null count is now read from each file's Parquet footer
  statistics (null_geoms.json, written by --measure) and stated as a number.

A passage is replaced only when it still matches the template exactly, so a
hand-written section is never overwritten. The overview's CRS paragraph is
shortened to the one sentence a reader cannot do without. Each subcatalog
AGENTS.md gets a table of its collections, built from collection.json.
Idempotent.

    python3 tools/dedupe_guides.py --measure   # refresh docs/null-geometries.json (network)
    python3 tools/dedupe_guides.py
    .venv/bin/python tools/refresh_asset_digests.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog"
NULLS = ROOT / "docs" / "null-geometries.json"
BASE = "https://data.source.coop/nlebovits/moldova-geodata/"
URL = "{url}"

SPATIAL = f"""## Spatial filtering

This file is Hilbert-ordered and carries a `bbox` struct with GeoParquet 1.1
covering metadata. That combination makes row groups spatially coherent, so a
bounding-box predicate lets the reader skip most of the file unread.

DuckDB does not apply it for you. Writing it yourself is worth 3-7x on a spatial
query, measured on this catalog:

```sql
INSTALL spatial; LOAD spatial;

-- bbox first, then the exact test on what survives
SELECT count(*)
FROM read_parquet('{URL}')
WHERE bbox.xmin >= 200000 AND bbox.xmax <= 210000
  AND bbox.ymin >= 180000 AND bbox.ymax <= 190000
  AND ST_Within(geometry, ST_MakeEnvelope(200000, 180000, 210000, 190000));
```

Coordinates are metres, so those bounds are a 10 km box.

"""

SPATIAL_NEW = """## Spatial filtering

The file is Hilbert-ordered and has a `bbox` covering column. Filter on `bbox`
before the exact predicate. The query and its measured speed-up are in the
catalog guide's [Spatial filtering](../../AGENTS.md#spatial-filtering) section.

"""

RELATED = f"""## Related collections

`cadastru/uat2` holds the 35 second-level administrative units and is the join
target for anything aggregated by raion or municipality. Both sides are EPSG:4026,
so a spatial join needs no transform. Prefilter on each raion's bounds so the
expensive predicate runs on a fraction of the rows:

```sql
INSTALL spatial; LOAD spatial;

WITH units AS (
  SELECT name, geometry,
         ST_XMin(geometry) x0, ST_YMin(geometry) y0,
         ST_XMax(geometry) x1, ST_YMax(geometry) y1
  FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/cadastru/uat2/cadastru_data_uat2.parquet')
)
SELECT u.name, count(*) AS n
FROM read_parquet('{URL}') x
JOIN units u
  ON x.bbox.xmin BETWEEN u.x0 AND u.x1
 AND x.bbox.ymin BETWEEN u.y0 AND u.y1
 AND ST_Within(ST_Centroid(x.geometry), u.geometry)
GROUP BY u.name
ORDER BY n DESC;
```

The catalog's own [AGENTS.md](../../AGENTS.md) covers the join keys and the quirks
that apply across every collection here.
"""

RELATED_NEW = """## Related collections

The other collections in `{group}` are listed in the [subcatalog guide](../AGENTS.md).
To aggregate by raion or municipality, join to `cadastru/uat2`, which is also
EPSG:4026. The bbox-prefiltered join is in the catalog guide's
[Joins](../../AGENTS.md#joins) section.
"""

NULL_BLOCK = f"""Rows carrying geometry. Some layers hold null geometries, so filter before a
spatial predicate:

```sql
INSTALL spatial; LOAD spatial;

SELECT count(*)
FROM read_parquet('{URL}')
WHERE geometry IS NOT NULL;
```

"""

ONE_NULL = f"""Rows carrying geometry. {{n}} {{rows}} a null geometry (Parquet footer
statistics), so filter before a spatial predicate:

```sql
INSTALL spatial; LOAD spatial;

SELECT count(*)
FROM read_parquet('{URL}')
WHERE geometry IS NOT NULL;
```

"""

CRS_OLD = """Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**: projected, in metres, and
the source's own system. They are not reprojected. `ST_Area` returns square metres
directly, and a spatial predicate written against a WGS84 envelope will match
nothing without raising an error."""

CRS_NEW = """Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform."""

TABLE_START = "<!-- collections:start -->"
TABLE_END = "<!-- collections:end -->"


def data_url(cdir: Path) -> str | None:
    doc = json.loads((cdir / "collection.json").read_text())
    href = next(a for a in doc["assets"].values() if "data" in a.get("roles", []))["href"]
    if "*" in href or not href.endswith(".parquet"):
        return None
    rel = cdir.relative_to(CATALOG).as_posix()
    return href if href.startswith("http") else f"{BASE}{rel}/{href.removeprefix('./')}"


def measure() -> None:
    import duckdb

    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs;")
    out = {}
    for cpath in sorted(CATALOG.glob("*/*/collection.json")):
        url = data_url(cpath.parent)
        if not url:
            continue
        total, with_stats, chunks = con.execute(
            "SELECT sum(stats_null_count), count(stats_null_count), count(*) "
            f"FROM parquet_metadata('{url}') WHERE path_in_schema = 'geometry'"
        ).fetchone()
        if with_stats == chunks:
            out[cpath.parent.relative_to(CATALOG).as_posix()] = int(total)
    NULLS.write_text(json.dumps(out, indent=1) + "\n")


def subcatalog_table(group: Path) -> str:
    rows = ["| Collection | Title | Rows |", "|---|---|---|"]
    for cpath in sorted(group.glob("*/collection.json")):
        doc = json.loads(cpath.read_text())
        n = doc.get("table:row_count")
        rows.append(f"| [`{group.name}/{cpath.parent.name}`]({cpath.parent.name}/AGENTS.md) "
                    f"| {doc['title']} | {f'{n:,}' if n is not None else ''} |")
    return (f"{TABLE_START}\n## Colecții / Коллекции / Collections\n\n"
            "Row counts come from each collection's `table:row_count`.\n\n"
            + "\n".join(rows) + f"\n{TABLE_END}\n")


def main() -> None:
    if "--measure" in sys.argv:
        measure()
        return
    nulls = json.loads(NULLS.read_text())
    counts = dict.fromkeys(["spatial", "related", "nulls", "crs"], 0)
    for guide in sorted(CATALOG.glob("*/*/AGENTS.md")):
        cdir = guide.parent
        rel = cdir.relative_to(CATALOG).as_posix()
        url = data_url(cdir)
        text = old = guide.read_text()
        if url:
            if SPATIAL.format(url=url) in text:
                text = text.replace(SPATIAL.format(url=url), SPATIAL_NEW)
                counts["spatial"] += 1
            if RELATED.format(url=url) in text:
                text = text.replace(RELATED.format(url=url), RELATED_NEW.format(group=cdir.parent.name))
                counts["related"] += 1
            block = NULL_BLOCK.format(url=url)
            if block in text and rel in nulls:
                n = nulls[rel]
                text = text.replace(block, ONE_NULL.format(url=url, n=n, rows="row has" if n == 1 else "rows have") if n else "")
                if not n:
                    text = text.replace(
                        "## Data quality\n\n",
                        "## Data quality\n\n- Every row has a geometry: the Parquet footer statistics "
                        "record no nulls\n  in `geometry`.\n", 1)
                counts["nulls"] += 1
        if CRS_OLD in text:
            text = text.replace(CRS_OLD, CRS_NEW)
            counts["crs"] += 1
        if text != old:
            guide.write_text(text)
    for group in sorted(p.parent for p in CATALOG.glob("*/catalog.json")):
        guide = group / "AGENTS.md"
        text = guide.read_text()
        table = subcatalog_table(group)
        if TABLE_START in text:
            text = re.sub(rf"{TABLE_START}.*?{TABLE_END}\n", lambda _: table, text, flags=re.S)
        else:
            text = text.rstrip("\n") + "\n\n" + table
        guide.write_text(text)
    print(counts)


if __name__ == "__main__":
    main()
