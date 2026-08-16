#!/usr/bin/env python3
"""Poll each workspace's WFS capabilities repeatedly and record the union.

geodata.gov.md sits behind several GeoServer backends whose configurations do
not agree. A single GetCapabilities request is therefore a sample, not an
inventory: `moldsilva:specii_de_baza_mod` was present in four of six requests
one minute and absent from eight consecutive requests the next, while a direct
GetFeature for it alternates between 82,664 features and "Feature type
unknown".

A mirror built from one sample silently drops whatever that backend was
missing. This polls until the union stops growing, writes it to
`docs/layer-union.json`, and reports which layers are intermittent so they can
be extracted by name with retries.

Usage:
    python3 tools/survey_layers.py                 # default 20 rounds
    python3 tools/survey_layers.py --rounds 40
"""

from __future__ import annotations

import argparse
import collections
import json
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from io import BytesIO
from pathlib import Path

BASE = "https://geodata.gov.md/geoserver"
WORKSPACES = [
    "cadastru_data",
    "maps",
    "corine",
    "moldsilva",
    "risk",
    "rgn",
    "utilities",
    "primaria_chisinau",
    "caroiaj",
]
OUT = Path(__file__).resolve().parent.parent / "docs" / "layer-union.json"
TIMEOUT = 90


def feature_types(workspace: str) -> dict[str, str]:
    """Layer name to title, from one capabilities request."""
    url = (
        f"{BASE}/{workspace}/wfs"
        "?service=WFS&version=2.0.0&request=GetCapabilities"
    )
    with urllib.request.urlopen(url, timeout=TIMEOUT) as response:
        raw = response.read()

    found = {}
    for element in ET.parse(BytesIO(raw)).getroot().iter():
        if not element.tag.endswith("FeatureType"):
            continue
        names = [c.text for c in element if c.tag.endswith("Name")]
        titles = [c.text for c in element if c.tag.endswith("Title")]
        if names:
            found[names[0]] = titles[0] if titles else ""
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rounds", type=int, default=20)
    parser.add_argument("--pause", type=float, default=3.0)
    args = parser.parse_args()

    union: dict[str, str] = {}
    titles: dict[str, set[str]] = collections.defaultdict(set)
    seen_in: collections.Counter[str] = collections.Counter()
    rounds_ok: collections.Counter[str] = collections.Counter()
    first_seen: dict[str, int] = {}

    for round_index in range(1, args.rounds + 1):
        for workspace in WORKSPACES:
            try:
                found = feature_types(workspace)
            except (urllib.error.URLError, ET.ParseError, OSError) as exc:
                print(f"  round {round_index} {workspace}: {exc}")
                continue
            rounds_ok[workspace] += 1
            for name, title in found.items():
                if name not in union:
                    first_seen[name] = round_index
                union[name] = title
                titles[name].add(title)
                seen_in[name] += 1
        print(f"round {round_index}: union={len(union)}")
        if round_index < args.rounds:
            time.sleep(args.pause)

    intermittent = {
        name: {
            "workspace": name.split(":")[0],
            "seen": seen_in[name],
            "of": rounds_ok[name.split(":")[0]],
            "first_seen_round": first_seen[name],
        }
        for name in union
        if seen_in[name] < rounds_ok[name.split(":")[0]]
    }
    divergent = {name: sorted(v) for name, v in titles.items() if len(v) > 1}

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(
        json.dumps(
            {
                "polled_rounds": args.rounds,
                "requests_per_workspace": dict(rounds_ok),
                "layer_count": len(union),
                "layers": dict(sorted(union.items())),
                "intermittent": intermittent,
                "divergent_titles": divergent,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n"
    )

    print(f"\nunion: {len(union)} layers -> {OUT.relative_to(OUT.parent.parent)}")
    print(f"intermittent: {len(intermittent)}")
    for name, info in sorted(intermittent.items()):
        print(f"  {name}: seen in {info['seen']}/{info['of']} requests")
    print(f"divergent titles: {len(divergent)}")
    for name, variants in sorted(divergent.items()):
        print(f"  {name}")
        for variant in variants:
            print(f"      {variant!r}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
