#!/usr/bin/env python3
"""Trim style legends to the values that actually occur in each collection.

The extractor converts the publisher's SLD faithfully, and the publisher's SLD
covers the full nomenclature rather than the subset present in Moldova. The
result is a legend that lists categories the map can never show:
`corine_change_2018_2023_aggregate` shipped 45 legend entries over data holding
11 distinct values, so three quarters of the legend was dead.

A legend listing ten categories over a map painted one colour is the most
common visible defect in a new catalog, and validation does not catch it.

This queries each collection's Parquet for the values actually present, drops
`match` branches for values that never occur, and reports any value that has no
branch and therefore falls through to the fallback colour unexplained.

Nothing is invented. Branches are only ever removed, and their colours come
from the publisher's own cartography.

Usage:
    python3 tools/prune_styles.py --root staging
    python3 tools/prune_styles.py --root staging --dry-run
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import duckdb


def match_expressions(style: dict):
    """Every `match` expression in a style, with the layer and paint key."""
    for layer in style.get("layers", []):
        for key, value in layer.get("paint", {}).items():
            if isinstance(value, list) and value and value[0] == "match":
                yield layer, key, value


def column_of(expression: list) -> str | None:
    getter = expression[1]
    if isinstance(getter, list) and len(getter) > 1 and getter[0] == "get":
        return getter[1]
    return None


def present_values(parquet: Path, column: str) -> set[str]:
    connection = duckdb.connect()
    try:
        rows = connection.execute(
            f'SELECT DISTINCT "{column}" FROM read_parquet(?)', [str(parquet)]
        ).fetchall()
    finally:
        connection.close()
    return {str(r[0]) for r in rows if r[0] is not None}


def prune(expression: list, keep: set[str]) -> tuple[list, int]:
    """A match expression carrying only branches whose value occurs.

    Shape is `["match", getter, v1, c1, v2, c2, ..., fallback]`, so the pairs
    sit between the getter and the trailing fallback.
    """
    head = expression[:2]
    fallback = expression[-1]
    pairs = expression[2:-1]

    kept = []
    dropped = 0
    seen: set[str] = set()
    for i in range(0, len(pairs) - 1, 2):
        value, colour = pairs[i], pairs[i + 1]
        values = value if isinstance(value, list) else [value]

        # Drop values that never occur, and values already claimed by an
        # earlier branch. The source SLD carries two rules per class, which
        # renders every legend entry twice; only the first can ever match, so
        # the second is invisible in the map and duplicated in the legend.
        surviving = [v for v in values if str(v) in keep and str(v) not in seen]
        if not surviving:
            dropped += 1
            continue
        seen |= {str(v) for v in surviving}
        kept.extend([surviving if len(surviving) > 1 else surviving[0], colour])

    return head + kept + [fallback], dropped


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("staging"))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    total_dropped = 0
    touched = 0
    unstyled_report = []

    for style_path in sorted(args.root.glob("*/*/styles/default.json")):
        collection = style_path.parent.parent
        parquet = sorted(collection.glob("*.parquet"))
        if not parquet:
            continue

        style = json.loads(style_path.read_text())
        changed = False
        dropped_here = 0

        for _layer, key, expression in list(match_expressions(style)):
            column = column_of(expression)
            if column is None:
                continue
            try:
                keep = present_values(parquet[0], column)
            except duckdb.Error:
                continue

            styled = set()
            for i in range(2, len(expression) - 1, 2):
                value = expression[i]
                styled |= {str(v) for v in (value if isinstance(value, list) else [value])}

            missing = keep - styled
            if missing:
                unstyled_report.append((collection.name, column, sorted(missing)))

            new_expression, dropped = prune(expression, keep)
            if dropped:
                for layer in style["layers"]:
                    if layer.get("paint", {}).get(key) is expression:
                        layer["paint"][key] = new_expression
                changed = True
                dropped_here += dropped

        if changed:
            touched += 1
            total_dropped += dropped_here
            print(f"  {collection.name}: dropped {dropped_here} dead branch(es)")
            if not args.dry_run:
                style_path.write_text(json.dumps(style, indent=2, ensure_ascii=False) + "\n")

    print(f"\n{touched} style(s) trimmed, {total_dropped} dead branch(es) removed")
    if unstyled_report:
        print("\nvalues present in data with no style branch (they take the fallback colour):")
        for name, column, values in unstyled_report:
            shown = ", ".join(values[:6])
            more = f" (+{len(values) - 6} more)" if len(values) > 6 else ""
            print(f"  {name}.{column}: {shown}{more}")
    if args.dry_run:
        print("\ndry run, nothing written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
