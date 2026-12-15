#!/usr/bin/env python3
"""Make every collection's default style load, and repair three SLD defects.

Adapted from the portolan-migrate skill's reference fix_styles.py. Idempotent.

    python3 tools/fix_styles.py
    .venv/bin/python tools/refresh_asset_digests.py

1. 60 of 67 styles declared `sources.data` as `{"type": "vector"}` with no
   URL, and the other 7 gave a bare relative path with no `pmtiles://`
   scheme. Neither loads in MapLibre, so no browser could draw the
   publisher's cartography. Each source now points at the archive the
   collection's `rel: pmtiles` link names, as `pmtiles://../<file>`.
2. No source declared a zoom range. MapLibre then assumes zoom 22, asks for
   tiles the archive lacks, and draws nothing past the archive's max zoom.
   The range is read from each published archive's PMTiles v3 header
   (bytes 100 and 101), so it is measured, not assumed.
3. The SLD converter can emit duplicate `match` keys, which leave later
   branches dead. They are dropped.
4. The geodetic network styles (rgn/*) draw a white halo circle under the
   mark with no stroke, which is invisible on a white background. The halo
   gets a stroke in the mark's colour.
5. No style carried a description, so a client that lists styles could only
   show a file name. Each gets `metadata.description` from its STAC asset.
"""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog"
BASE = "https://data.source.coop/nlebovits/moldova-geodata/"


def header_zooms(url: str, local: Path) -> tuple[int, int]:
    # A local archive (for example one just rebuilt by tools/retile.py and not
    # yet published) is what the style will be published beside, so it wins.
    if local.is_file():
        head = local.read_bytes()[:127]
    else:
        req = urllib.request.Request(url, headers={"Range": "bytes=0-126"})
        with urllib.request.urlopen(req, timeout=60) as r:
            head = r.read(127)
    if head[:7] != b"PMTiles" or head[7] != 3:
        raise SystemExit(f"{url}: not a PMTiles v3 archive")
    return head[100], head[101]


def dedupe_match(expr):
    if not (isinstance(expr, list) and expr and expr[0] == "match"):
        return expr, 0
    head, body, fallback = expr[:2], expr[2:-1], expr[-1]
    out, seen, dropped = [], set(), 0
    for i in range(0, len(body) - 1, 2):
        key = json.dumps(body[i], sort_keys=True)
        if key in seen:
            dropped += 1
            continue
        seen.add(key)
        out += [body[i], body[i + 1]]
    return head + out + [fallback], dropped


def main() -> None:
    sourced = deduped = haloed = 0
    for cpath in sorted(CATALOG.glob("*/*/collection.json")):
        doc = json.loads(cpath.read_text())
        rel = cpath.parent.relative_to(CATALOG).as_posix()
        pm = [link for link in doc["links"] if link["rel"] == "pmtiles"]
        if not pm:
            continue
        pm_file = pm[0]["href"].removeprefix("./")
        url = f"pmtiles://../{pm_file}"
        zooms: dict[str, tuple[int, int]] = {}
        for spath in sorted((cpath.parent / "styles").glob("*.json")):
            style = json.loads(spath.read_text())
            for src in style.get("sources", {}).values():
                lo, hi = zooms.get(pm_file) or zooms.setdefault(
                    pm_file, header_zooms(f"{BASE}{rel}/{pm_file}", cpath.parent / pm_file))
                if (src.get("url"), src.get("minzoom"), src.get("maxzoom")) != (url, lo, hi):
                    src.update({"type": "vector", "url": url, "minzoom": lo, "maxzoom": hi})
                    sourced += 1
            asset = next((a for a in doc["assets"].values()
                          if a.get("href", "").removeprefix("./") == f"styles/{spath.name}"), {})
            if asset.get("description"):
                style.setdefault("metadata", {})["description"] = asset["description"]
            layers = style.get("layers", [])
            for layer in layers:
                paint = layer.get("paint") or {}
                for prop, val in list(paint.items()):
                    new, n = dedupe_match(val)
                    if n:
                        paint[prop] = new
                        deduped += n
            if rel.startswith("rgn/"):
                marks = [lyr for lyr in layers if lyr["type"] == "circle"
                         and lyr.get("paint", {}).get("circle-color") != "#ffffff"]
                for layer in layers:
                    paint = layer.get("paint") or {}
                    if (layer["type"] == "circle" and paint.get("circle-color") == "#ffffff"
                            and not paint.get("circle-stroke-width") and marks):
                        paint["circle-stroke-color"] = marks[0]["paint"]["circle-color"]
                        paint["circle-stroke-width"] = 1.5
                        haloed += 1
            spath.write_text(json.dumps(style, indent=2, ensure_ascii=False) + "\n")
    print(f"sources fixed {sourced}, duplicate match keys dropped {deduped}, halos outlined {haloed}")


if __name__ == "__main__":
    main()
