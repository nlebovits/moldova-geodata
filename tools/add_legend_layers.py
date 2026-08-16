#!/usr/bin/env python3
"""Give line and point collections a legend the browser can derive.

The data browser builds a legend from exactly one shape: a `fill` layer whose
`fill-color` is a `match` or `step` array. An `interpolate` yields nothing, a
`case` yields nothing, and line, circle, and symbol layers yield nothing at
all, whatever their paint carries.

That leaves most of this catalog painting meaningful colour with nothing to
read it by. `maps_hydrography_line` draws 19 distinct colours keyed on
`layer_code`, a column the source publishes no code list for, and offers the
reader no key whatsoever.

This appends a `fill` layer carrying the same `match` expression as the line or
circle layer it accompanies. On line and point geometry a fill paints nothing,
so the map is unchanged; the browser reads the expression and renders the
legend. The colours in the legend are the colours the visible layer paints,
because both come from the same expression.

The companion layer is marked with `portolan:legend_only` and named
`legend-<source layer id>`, so nobody later mistakes it for cartography that
failed to render.

Usage:
    python3 tools/add_legend_layers.py --root staging
    python3 tools/add_legend_layers.py --root staging --dry-run
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

LEGEND_KINDS = {"match", "step"}
PAINTED = {"line-color", "circle-color", "text-color", "icon-color"}


def has_legend(style: dict) -> bool:
    """True when the browser can already derive a legend from this style."""
    for layer in style.get("layers", []):
        if layer.get("type") != "fill":
            continue
        colour = layer.get("paint", {}).get("fill-color")
        if isinstance(colour, list) and colour and colour[0] in LEGEND_KINDS:
            return True
    return False


def categorical_source(style: dict) -> tuple[dict, list] | None:
    """The first non-fill layer painting a categorical expression."""
    for layer in style.get("layers", []):
        if layer.get("type") == "fill":
            continue
        for key, value in layer.get("paint", {}).items():
            if key not in PAINTED:
                continue
            if isinstance(value, list) and value and value[0] in LEGEND_KINDS:
                return layer, value
    return None


def companion(source_layer: dict, expression: list) -> dict:
    return {
        "id": f"legend-{source_layer.get('id', 'layer')}",
        "type": "fill",
        "source": source_layer.get("source", "data"),
        "source-layer": source_layer.get("source-layer", ""),
        # Fills do not render on line or point geometry, so this changes
        # nothing on the map. It exists so the browser can read the expression.
        "paint": {"fill-color": expression, "fill-opacity": 0},
        "portolan:legend_only": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("staging"))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    added = skipped_have = skipped_none = 0

    for style_path in sorted(args.root.glob("*/*/styles/default.json")):
        name = style_path.parent.parent.name
        style = json.loads(style_path.read_text())

        if has_legend(style):
            skipped_have += 1
            continue

        found = categorical_source(style)
        if found is None:
            skipped_none += 1
            continue

        source_layer, expression = found
        branches = (len(expression) - 3) // 2
        if branches < 2:
            # A legend with one entry tells a reader nothing they cannot see.
            skipped_none += 1
            continue
        print(f"  {name}: legend for {branches} categories on {expression[1][1]}")

        if not args.dry_run:
            style.setdefault("layers", []).append(companion(source_layer, expression))
            style_path.write_text(json.dumps(style, indent=2, ensure_ascii=False) + "\n")
        added += 1

    print(
        f"\n{added} legend layer(s) added; "
        f"{skipped_have} already had one; {skipped_none} had nothing categorical"
    )
    if args.dry_run:
        print("dry run, nothing written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
