#!/usr/bin/env python3
"""Add measured examples to column notes that only give a distinct count.

The source publishes no data dictionary, so many column descriptions say
only "2,895 distinct values." That number does not show the value format,
such as an area stored as text or a sheet code. This keeps the count and adds
what the data shows, measured over every row:

* text columns: the three most frequent values (ties broken by value), when
  each is at most 40 characters;
* numeric columns: the minimum and maximum.

It changes the collection's `table:columns` description and the matching
row of the AGENTS.md schema table, unless the guide already has a
distribution table for that column. A note that says anything other
than the bare count is left alone. Idempotent.

    python3 tools/column_examples.py [SRC_DIR]
    .venv/bin/python tools/refresh_asset_digests.py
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
BARE = re.compile(r"^([\d,]+) distinct values(?:, one per row)?(?:; (?:most frequent|unique; for example|for example|range) [^\n]*)?\.?$")
LIMIT = 100_000_000
NUMERIC = ("TINYINT", "SMALLINT", "INTEGER", "BIGINT", "HUGEINT", "FLOAT", "DOUBLE", "DECIMAL",
           "UTINYINT", "USMALLINT", "UINTEGER", "UBIGINT")


def q(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def num(v) -> str:
    return f"{v:,}" if isinstance(v, int) else f"{v:,.6g}"


def main() -> None:
    local = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs;")
    changed = 0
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
        types = {r[0]: r[1] for r in con.execute(f"DESCRIBE SELECT * FROM read_parquet('{src}')").fetchall()}
        rows = con.execute(f"SELECT count(*) FROM read_parquet('{src}')").fetchone()[0]
        guide = cdir / "AGENTS.md"
        text = guide.read_text()
        for col in doc.get("table:columns", []):
            m = BARE.match(col.get("description", ""))
            dtype = types.get(col["name"], "")
            if not m:
                continue
            unique = False
            if dtype == "VARCHAR":
                vals = [v for (v,) in con.execute(
                    f"SELECT {q(col['name'])} v FROM read_parquet('{src}') WHERE v IS NOT NULL "
                    "GROUP BY v ORDER BY count(*) DESC, v LIMIT 3").fetchall()]
                if not vals or any(len(v) > 40 or "`" in v or "|" in v or "\n" in v for v in vals):
                    continue
                unique = int(m.group(1).replace(",", "")) == rows
                extra = ("for example " if unique else "most frequent ") + ", ".join(
                    f"`{v}`" for v in vals)
            elif dtype.startswith(NUMERIC):
                lo, hi = con.execute(f"SELECT min({q(col['name'])}), max({q(col['name'])}) "
                                     f"FROM read_parquet('{src}')").fetchone()
                if lo is None:
                    continue
                extra = f"range {num(lo)} to {num(hi)}"
            else:
                continue
            per_row = ", one per row" if dtype == "VARCHAR" and unique else ""
            new = f"{m.group(1)} distinct values{per_row}; {extra}."
            old_note = col["description"].rstrip(".")
            col["description"] = new
            row = re.compile(rf"^(\| `{re.escape(col['name'])}` \| [^|]+ \| ){re.escape(old_note)} \|$", re.M)
            # A guide that already tabulates this column's values keeps the bare
            # count in its schema row, so the values are stated once there.
            tabulated = f"`{col['name']}`, {m.group(1)} distinct values, most common first" in text
            shown = f"{m.group(1)} distinct values" if tabulated else new.rstrip(".")
            text = row.sub(lambda r: r.group(1) + shown + " |", text)
            changed += 1
        cpath.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
        guide.write_text(text)
    print(f"column notes extended: {changed}")


if __name__ == "__main__":
    main()
