#!/usr/bin/env python3
"""Write a measured "Geometry" section into each collection guide.

Many collection guides said little about what a row looks like, which left
the small layers indistinguishable from one another. This measures, over every
row of the published GeoParquet:

* the geometry types and how many rows have each,
* the extent in EPSG:4026 metres,
* the median and range of feature area (polygons) or length (lines), which
  is computed in the file's own projected CRS and so is exact in metres.

The section sits between marker comments and is rewritten on each run.
Collections that are partitioned or larger than 100 MB are skipped; their
guides already describe them by hand.

    python3 tools/measure_geometry.py [SRC_DIR]

SRC_DIR, when given, holds local copies of the GeoParquet in the catalog
layout and is read instead of the network.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog"
BASE = "https://data.source.coop/nlebovits/moldova-geodata/"
START, END = "<!-- geometry:start -->", "<!-- geometry:end -->"
LIMIT = 100_000_000


def fmt_area(m2: float) -> str:
    return f"{m2 / 1e6:,.2f} km²" if m2 >= 1e5 else f"{m2:,.0f} m²"


def fmt_len(m: float) -> str:
    return f"{m / 1e3:,.2f} km" if m >= 1e4 else f"{m:,.0f} m"


def section(con, src: str) -> str:
    types = con.execute(f"""
        SELECT replace(ST_GeometryType(geometry)::VARCHAR, '_', '') t, count(*) n
        FROM read_parquet('{src}') WHERE geometry IS NOT NULL GROUP BY 1 ORDER BY 2 DESC""").fetchall()
    x0, y0, x1, y1 = con.execute(f"""
        SELECT min(ST_XMin(geometry)), min(ST_YMin(geometry)), max(ST_XMax(geometry)), max(ST_YMax(geometry))
        FROM read_parquet('{src}')""").fetchone()
    lines = [START, "## Geometry", "",
             "Measured over every row of the published file by `tools/measure_geometry.py`.", ""]
    lines.append("- Types: " + ", ".join(f"{n:,} `{t}`" for t, n in types) + ".")
    lines.append(f"- Extent (EPSG:4026): x {x0:,.0f} to {x1:,.0f} m, y {y0:,.0f} to {y1:,.0f} m "
                 f"({(x1 - x0) / 1e3:,.1f} × {(y1 - y0) / 1e3:,.1f} km).")
    kinds = {t for t, _ in types}
    if any("POLYGON" in t for t in kinds):
        lo, med, hi = con.execute(f"""
            SELECT min(a), median(a), max(a) FROM (SELECT ST_Area(geometry) a FROM read_parquet('{src}')
            WHERE ST_GeometryType(geometry)::VARCHAR LIKE '%POLYGON')""").fetchone()
        lines.append(f"- Polygon area: median {fmt_area(med)}, range {fmt_area(lo)} to {fmt_area(hi)}.")
    if any("LINESTRING" in t for t in kinds):
        lo, med, hi = con.execute(f"""
            SELECT min(a), median(a), max(a) FROM (SELECT ST_Length(geometry) a FROM read_parquet('{src}')
            WHERE ST_GeometryType(geometry)::VARCHAR LIKE '%LINESTRING')""").fetchone()
        lines.append(f"- Line length: median {fmt_len(med)}, range {fmt_len(lo)} to {fmt_len(hi)}.")
    return "\n".join(lines) + "\n" + END + "\n"


def main() -> None:
    local = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;")
    done = 0
    for cpath in sorted(CATALOG.glob("*/*/collection.json")):
        cdir = cpath.parent
        rel = cdir.relative_to(CATALOG).as_posix()
        doc = json.loads(cpath.read_text())
        data = next(a for a in doc["assets"].values() if "data" in a.get("roles", []))
        href = data["href"]
        if "*" in href or not href.endswith(".parquet") or data.get("file:size", 0) > LIMIT:
            continue
        name = href.removeprefix("./")
        src = local / rel / name if local and (local / rel / name).exists() else f"{BASE}{rel}/{name}"
        guide = cdir / "AGENTS.md"
        text = guide.read_text()
        block = section(con, src)
        if START in text:
            text = re.sub(rf"(?<!\n\n){START}", "\n" + START, text)
            text = re.sub(rf"{START}.*?{END}\n", lambda _: block, text, flags=re.S)
        elif "\n## Data quality" in text:
            text = text.replace("\n## Data quality", "\n\n" + block + "\n## Data quality", 1)
        else:
            continue
        guide.write_text(text)
        done += 1
    print(f"geometry sections written: {done}")


if __name__ == "__main__":
    main()
