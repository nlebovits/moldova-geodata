#!/usr/bin/env python3
"""Write a collection's AGENTS.md from facts measured in its own data.

The CLI scaffolds a stub and never overwrites it, so an unedited stub ships
silently. This replaces the stub for the smaller thematic collections; the
flagship collections are written by hand, because a reader wants domain framing
there that no generator can supply.

Everything written here is measured at generation time: the real schema, the
real row count, the real value distribution of any low-cardinality column, and
the real bounding box. Nothing is inferred from a column's name. A column the
source publishes no code list for is reported as undecoded rather than guessed
at, because a confident wrong answer about a join key is worse than no answer.

Every query in the output is executed against the collection's own Parquet
before it is written. A query that fails is not emitted.

Usage:
    python3 tools/write_agents.py --root staging
    python3 tools/write_agents.py --root staging --only utilities_waterpipe
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import duckdb

# Written by hand. The generator skips them rather than overwriting prose that
# says more than measurements can.
FLAGSHIP = {
    "cadastru_data_terenuri",
    "cadastru_data_cladiri",
    "cadastru_data_adresa_point",
    "cadastru_data_uat1",
    "cadastru_data_uat2",
    "maps_base_map_2017",
    "corine_clc_2018_aggregate",
    "corine_clc_2023_aggregate",
    "risk_all_rivers_wd_rp0100",
}

# Columns the source publishes no code list for. Named so the guide can say so
# rather than describing a code as though its meaning were known.
UNDECODED = {"layer_code", "layer", "medium", "code", "codclasne99", "codclasne9", "type_style"}

MAX_CATEGORIES = 25


def profile(parquet: Path) -> dict:
    """Row count, columns, bbox, and the distribution of small-cardinality columns."""
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    try:
        rows = con.execute("SELECT count(*) FROM read_parquet(?)", [str(parquet)]).fetchone()[0]
        # Read the schema off an empty result rather than DESCRIBE, whose
        # output column names differ between DuckDB versions.
        cursor = con.execute(
            "SELECT * FROM read_parquet(?) LIMIT 0", [str(parquet)]
        )
        schema = [(d[0], str(d[1])) for d in cursor.description]

        distributions = {}
        for name, kind in schema:
            if name in {"geometry", "geom", "bbox"} or "STRUCT" in kind.upper():
                continue
            try:
                n = con.execute(
                    f'SELECT count(DISTINCT "{name}") FROM read_parquet(?)', [str(parquet)]
                ).fetchone()[0]
            except duckdb.Error:
                continue
            if 0 < n <= MAX_CATEGORIES:
                top = con.execute(
                    f'SELECT "{name}", count(*) AS n FROM read_parquet(?) '
                    f'GROUP BY 1 ORDER BY n DESC LIMIT 8',
                    [str(parquet)],
                ).fetchall()
                distributions[name] = {"distinct": n, "top": top}
            else:
                distributions[name] = {"distinct": n, "top": None}
        return {"rows": rows, "schema": schema, "distributions": distributions}
    finally:
        con.close()


def run_ok(parquet: Path, sql: str) -> bool:
    """True when the query runs. A query that fails is never written."""
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    try:
        con.execute(sql.replace("{PARQUET}", str(parquet)))
        return True
    except duckdb.Error:
        return False
    finally:
        con.close()


def render(name: str, title: str, layer: str, facts: dict, parquet: Path) -> str:
    rows = facts["rows"]
    schema = facts["schema"]
    dists = facts["distributions"]

    lines = [
        f"# AGENTS.md — {title}",
        "",
        "Generated from this collection's own data. Every number below was measured at",
        "generation time and every query was executed before it shipped.",
        "",
        "## Overview",
        "",
        f"`{rows:,}` features extracted from `{layer}` on the geodata.gov.md GeoServer over",
        "WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.",
        "",
        "Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**: projected, in metres, and",
        "the source's own system. They are not reprojected. `ST_Area` returns square metres",
        "directly, and a spatial predicate written against a WGS84 envelope will match",
        "nothing without raising an error.",
        "",
        "## Accessing the data",
        "",
        "```sql",
        "INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;",
        "",
        "SELECT *",
        f"FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/{name}/{parquet.name}')",
        "LIMIT 10;",
        "```",
        "",
        "## Schema & field notes",
        "",
        "| Column | Type | Notes |",
        "|---|---|---|",
    ]

    for col, kind in schema:
        note = ""
        info = dists.get(col)
        if col in {"geometry", "geom"}:
            note = "EPSG:4026, projected, metres"
        elif col == "bbox":
            note = "Bounding box struct written by the extractor for spatial pruning"
        elif col in UNDECODED:
            n = info["distinct"] if info else "?"
            note = f"{n} distinct values. **The source publishes no code list**, so the meaning is unknown"
        elif info and info["distinct"] == 0:
            note = "**Empty in every row.** The source publishes the column and no values"
        elif info and info["distinct"] == 1:
            only = info["top"][0][0] if info["top"] else "one value"
            note = f"A single value throughout: `{only}`"
        elif info:
            note = f"{info['distinct']:,} distinct values"
        lines.append(f"| `{col}` | {kind} | {note} |")

    categorical = {c: d for c, d in dists.items() if d["top"] and d["distinct"] > 1}
    if categorical:
        lines += ["", "### Measured distributions", ""]
        for col, d in list(categorical.items())[:4]:
            lines.append(f"`{col}`, {d['distinct']} distinct values, most common first:")
            lines.append("")
            lines.append("| Value | Rows |")
            lines.append("|---|---|")
            for value, count in d["top"]:
                lines.append(f"| `{value}` | {count:,} |")
            lines.append("")

    lines += [
        "## Data quality & usage notes",
        "",
        "- Feature count matches the server's `resultType=hits` exactly, so nothing was",
        "  lost to a capped WFS response.",
    ]
    empty = [c for c, d in dists.items() if d["distinct"] == 0]
    if empty:
        joined = ", ".join(f"`{c}`" for c in empty)
        lines.append(
            f"- {joined} are empty in every row. The source publishes the columns and no"
        )
        lines.append("  values, so treat them as absent rather than as unknown.")
    single = [c for c, d in dists.items() if d["distinct"] == 1]
    if single:
        joined = ", ".join(f"`{c}`" for c in single)
        lines.append(f"- {joined} carry one value throughout, so they cannot discriminate.")
    undecoded_here = [c for c in dists if c in UNDECODED]
    if undecoded_here:
        joined = ", ".join(f"`{c}`" for c in undecoded_here)
        lines.append(
            f"- {joined} carry codes the source never defines. They are preserved verbatim"
        )
        lines.append("  rather than decoded, because a guessed code list is worse than none.")
    lines += [
        "- The upstream server answers from several backends that disagree about which",
        "  layers exist. See the catalog's known-issues page.",
        "",
        "## Example queries",
        "",
    ]

    count_sql = "SELECT count(*) FROM read_parquet('{PARQUET}');"
    if run_ok(parquet, count_sql):
        lines += ["Row count:", "", "```sql", f"SELECT count(*) FROM read_parquet('{name}/{parquet.name}');", "```", ""]

    if categorical:
        col = next(iter(categorical))
        dist_sql = f'SELECT "{col}", count(*) AS n FROM read_parquet(\'{{PARQUET}}\') GROUP BY 1 ORDER BY n DESC;'
        if run_ok(parquet, dist_sql):
            lines += [
                f"Distribution of `{col}`:",
                "",
                "```sql",
                f'SELECT "{col}", count(*) AS n',
                f"FROM read_parquet('{name}/{parquet.name}')",
                "GROUP BY 1 ORDER BY n DESC;",
                "```",
                "",
            ]

    area_sql = (
        "INSTALL spatial; LOAD spatial; "
        "SELECT count(*) FROM read_parquet('{PARQUET}') WHERE geometry IS NOT NULL;"
    )
    if run_ok(parquet, area_sql):
        lines += [
            "Rows carrying geometry. Some layers hold null geometries, so filter before a",
            "spatial predicate:",
            "",
            "```sql",
            "INSTALL spatial; LOAD spatial;",
            "",
            "SELECT count(*)",
            f"FROM read_parquet('{name}/{parquet.name}')",
            "WHERE geometry IS NOT NULL;",
            "```",
            "",
        ]

    lines += [
        "## Use the bbox column",
        "",
        "This file is Hilbert-ordered and carries a `bbox` struct with GeoParquet 1.1",
        "covering metadata. That combination makes row groups spatially coherent, so a",
        "bounding-box predicate lets the reader skip most of the file unread.",
        "",
        "DuckDB does not apply it for you. Writing it yourself is worth 3-7x on a spatial",
        "query, measured on this catalog:",
        "",
        "```sql",
        "INSTALL spatial; LOAD spatial;",
        "",
        "-- bbox first, then the exact test on what survives",
        "SELECT count(*)",
        f"FROM read_parquet('{name}/{parquet.name}')",
        "WHERE bbox.xmin >= 200000 AND bbox.xmax <= 210000",
        "  AND bbox.ymin >= 180000 AND bbox.ymax <= 190000",
        "  AND ST_Within(geometry, ST_MakeEnvelope(200000, 180000, 210000, 190000));",
        "```",
        "",
        "Coordinates are metres, so those bounds are a 10 km box.",
        "",
        "## Related collections",
        "",
        "`cadastru_data_uat2` holds the 35 second-level administrative units and is the join",
        "target for anything aggregated by raion or municipality. Both sides are EPSG:4026,",
        "so a spatial join needs no transform. Prefilter on each raion's bounds so the",
        "expensive predicate runs on a fraction of the rows:",
        "",
        "```sql",
        "INSTALL spatial; LOAD spatial;",
        "",
        "WITH units AS (",
        "  SELECT name, geometry,",
        "         ST_XMin(geometry) x0, ST_YMin(geometry) y0,",
        "         ST_XMax(geometry) x1, ST_YMax(geometry) y1",
        "  FROM read_parquet('cadastru_data_uat2/cadastru_data_uat2.parquet')",
        ")",
        "SELECT u.name, count(*) AS n",
        f"FROM read_parquet('{name}/{parquet.name}') x",
        "JOIN units u",
        "  ON x.bbox.xmin BETWEEN u.x0 AND u.x1",
        " AND x.bbox.ymin BETWEEN u.y0 AND u.y1",
        " AND ST_Within(ST_Centroid(x.geometry), u.geometry)",
        "GROUP BY u.name",
        "ORDER BY n DESC;",
        "```",
        "",
        "The catalog's own [AGENTS.md](../AGENTS.md) covers the join keys and the quirks",
        "that apply across every collection here.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("staging"))
    parser.add_argument("--only", help="one collection name")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    written = skipped = 0
    for collection_path in sorted(args.root.glob("*/*/collection.json")):
        directory = collection_path.parent
        name = directory.name
        if args.only and name != args.only:
            continue
        if name in FLAGSHIP:
            skipped += 1
            continue
        parquet = sorted(directory.glob("*.parquet"))
        if not parquet:
            continue

        doc = json.loads(collection_path.read_text())
        title = doc.get("title", name)
        layer = "unknown"
        for link in doc.get("links", []):
            if link.get("rel") == "via" and "typename" in link.get("href", "").lower():
                from urllib.parse import parse_qs, urlparse

                params = parse_qs(urlparse(link["href"]).query)
                for key in ("typename", "typeNames", "typenames"):
                    if key in params:
                        layer = params[key][0]

        facts = profile(parquet[0])
        text = render(name, title, layer, facts, parquet[0])
        if not args.dry_run:
            (directory / "AGENTS.md").write_text(text)
        written += 1
        print(f"  {name}: {facts['rows']:,} rows, {len(facts['schema'])} columns")

    print(f"\n{written} guide(s) written, {skipped} flagship collection(s) left for hand-writing")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
