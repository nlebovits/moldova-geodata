#!/usr/bin/env python3
"""Decide what the maps workspace contributes to the catalog, and why.

The `maps` workspace publishes 132 layers holding 33.4 million features. Taking
all of it would be a worse catalog than taking part of it, for two reasons that
only showed up once the source was measured rather than read.

**The 90 `lm17_*` layers are one dataset.** They share the schema
`gid, layer, z, medium, layer_name` and differ only by feature class: veranda,
chimney edge, brick wall, roof outline. The split is how GeoServer publishes a
CAD drawing, not how the data is modelled. Ninety collections would mean ninety
cards, ninety thumbnails, and ninety agent guides for one base map. They merge
into a single collection partitioned on `layer_name`.

**The contour labels are not data.** `maps:layer_2001_text` holds 12.4 million
points whose columns are `objectid, text_angle, text_size, textstring`, where
`textstring` is an elevation rendered as a string such as "216.00". A row is a
label placement for a renderer: a position, a rotation, and a font size. The
elevation it carries already exists in the contour lines beside it and in the
DTM. That is 37% of the workspace, and it belongs in a cartographic pipeline
rather than in a mirror.

`linemap2011_*` is the 2011 edition of the same linework that `lm17_*`
supersedes.

This module holds the decision and the reason for each layer. It writes
`docs/layer-inventory.json`, which records every source layer with a status, so
a reader can see what was taken, what was merged, and what was left behind.

Usage:
    python3 tools/curate_maps.py --hits <maps_hits.json> --union <layer_union.json>
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "docs" / "layer-inventory.json"

MERGE_TARGET = "maps_base_map_2017"

REASONS = {
    "merged": (
        "Part of the 2017 base map. These 90 layers share one schema and differ "
        "only by feature class, so they are published here as a single collection "
        f"partitioned on layer_name rather than as 90 near-identical collections."
    ),
    "omitted-labels": (
        "Cartographic label placement, not data. Each row is a point carrying a "
        "rotation angle, a font size, and an elevation as a text string. The "
        "elevation is already available in the contour line layers and in the DTM, "
        "so these rows add rendering instructions rather than information."
    ),
    "omitted-superseded": (
        "The 2011 edition of the linework that the 2017 base map supersedes. "
        "Carried neither as data nor as a WMS reference, because the same ground "
        "is covered by a newer survey in this catalog."
    ),
    "mirrored": "Extracted to GeoParquet and published as its own collection.",
}


def classify(layer: str, title: str) -> str:
    leaf = layer.split(":", 1)[1]
    if leaf.startswith("lm17_"):
        return "merged"
    if leaf.startswith("linemap2011"):
        return "omitted-superseded"
    if leaf.startswith("layer_") and leaf.endswith("_text"):
        return "omitted-labels"
    return "mirrored"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hits", type=Path, required=True)
    parser.add_argument("--union", type=Path, required=True)
    args = parser.parse_args()

    hits = json.loads(args.hits.read_text())
    union = json.loads(args.union.read_text())

    entries = {}
    totals: dict[str, list[int]] = {}
    for layer, title in sorted(union.items()):
        if not layer.startswith("maps:"):
            continue
        status = classify(layer, title)
        count = hits.get(layer)
        entries[layer] = {
            "title": title,
            "status": status,
            "features": count,
            "reason": REASONS[status],
            **({"merged_into": MERGE_TARGET} if status == "merged" else {}),
        }
        bucket = totals.setdefault(status, [0, 0])
        bucket[0] += 1
        bucket[1] += count or 0

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(
        json.dumps(
            {
                "_about": (
                    "Every layer the maps workspace publishes, and what this catalog "
                    "did with it. A curated catalog owes the reader an account of what "
                    "it left out."
                ),
                "measured": "2026-08-16, against WFS 2.0.0 resultType=hits",
                "summary": {
                    status: {"layers": c, "features": f}
                    for status, (c, f) in sorted(totals.items())
                },
                "layers": entries,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n"
    )

    print(f"{'status':<22}{'layers':>7}{'features':>14}")
    for status, (count, features) in sorted(totals.items()):
        print(f"{status:<22}{count:>7}{features:>14,}")
    print(f"\nwrote {OUT.relative_to(REPO)}")

    keep = [
        layer
        for layer, entry in entries.items()
        if entry["status"] in {"merged", "mirrored"}
    ]
    (REPO / "staging" / "maps_layers.txt").write_text("\n".join(sorted(keep)) + "\n")
    print(f"wrote staging/maps_layers.txt with {len(keep)} layers to extract")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
