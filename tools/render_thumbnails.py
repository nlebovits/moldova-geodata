#!/usr/bin/env python3
"""Re-render every data collection's thumbnail through chiitiler.

`portolan add` writes thumbnails with matplotlib and contextily. Two of the 64
it produced here are wrong in a way no validator catches: `rgn_pgtgeo` and
`risk_all_rivers_dam_breach` both render a South African basemap under Moldovan
data. The PMTiles headers for both are correct Moldova, so the archives are
fine and the renderer is not.

Rather than repair two images and leave sixty-two from the same renderer
unchecked, this re-renders all of them from the same source the browser uses:
the collection's own `styles/default.json` over its own PMTiles, through
MapLibre GL Native. Every image then comes from one path and gets one gate.

Framing is most of the work. The browser card is 350-700 px wide and 250 px
tall, so a thumbnail is judged at roughly 3:2. Passing a collection's raw extent
gives a tall sliver floating in a wide card. `frame.py` pads the short axis to
3:2 without stretching anything, and for dense collections this picks a window
over the densest cell instead, because 5.2 million parcels at national zoom are
a grey rectangle.

Usage:
    python3 tools/render_thumbnails.py --dry-run
    python3 tools/render_thumbnails.py
    python3 tools/render_thumbnails.py --only cadastru_data_terenuri
"""

from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CATALOG = REPO / "catalog"
STAGING = REPO / "staging"
WORK = Path(os.environ.get(
    "THUMB_WORK",
    "/tmp/user/1000/claude-1000/-home-nissim-Documents-dev-portolan-"
    "portolan-test-data/0e6e0ae7-c2ed-424b-a6b7-bac458e297e8/scratchpad/thumbs",
))

SIZE = 1024
MAX_WINDOW_ZOOM = 16

# Collections whose whole extent is the point of the picture. A boundary layer
# framed on one dense cell is just a close-up of an arbitrary border.
WHOLE_EXTENT = (
    "border", "limit", "hotarul", "delimitarea", "uat1", "uat2", "caroiaj",
    "fondul_silvic", "nucleul_istoric", "gestiune",
)


def frame(args: list[str]) -> dict:
    out = subprocess.run(
        [sys.executable, str(WORK / "frame.py"), *args],
        capture_output=True, text=True, check=True,
    )
    return json.loads(out.stdout)


def staging_dir(name: str) -> Path | None:
    """Where the data and the thumbnail live. catalog/ holds metadata only."""
    for candidate in STAGING.rglob(name):
        if candidate.is_dir() and any(candidate.glob("*.pmtiles")):
            return candidate
    return None


def thumbnail_href(doc: dict) -> str | None:
    for asset in doc.get("assets", {}).values():
        if "thumbnail" in (asset.get("roles") or []):
            return asset["href"]
    return None


def dense_center(collection: Path, epsg: int | None) -> tuple[float, float] | None:
    """Longitude and latitude of the densest cell, via the bbox struct column.

    Every asset here is GeoParquet 1.1 with a bbox covering, so the centroids
    come out of a column rather than out of the geometry, and no spatial index
    is needed to find where the data actually piles up. The bbox is in the
    source CRS (metres), so the winning cell's centre is transformed once at the
    end rather than transforming five million rows.
    """
    import duckdb

    parquets = sorted(collection.glob("*.parquet"))
    if not parquets:
        parquets = sorted(collection.rglob("*.parquet"))
    if not parquets:
        return None
    source = str(parquets[0]) if len(parquets) == 1 else str(collection / "**" / "*.parquet")

    connection = duckdb.connect()
    connection.execute("INSTALL spatial; LOAD spatial;")
    connection.execute("SET geometry_always_xy = true;")
    try:
        columns = {
            row[0] for row in connection.execute(
                f"DESCRIBE SELECT * FROM read_parquet('{source}')"
            ).fetchall()
        }
        if "bbox" not in columns:
            return None
        # 4 km cells: fine enough to isolate a town, coarse enough that a single
        # street does not win.
        cell = 4000.0
        row = connection.execute(
            f"""
            WITH c AS (
              SELECT (bbox.xmin + bbox.xmax) / 2 AS x,
                     (bbox.ymin + bbox.ymax) / 2 AS y
              FROM read_parquet('{source}')
            ), g AS (
              SELECT floor(x / {cell}) gx, floor(y / {cell}) gy, count(*) n
              FROM c GROUP BY 1, 2 ORDER BY n DESC LIMIT 1
            )
            SELECT avg(c.x), avg(c.y), count(*)
            FROM c, g
            WHERE c.x BETWEEN (g.gx - 1) * {cell} AND (g.gx + 2) * {cell}
              AND c.y BETWEEN (g.gy - 1) * {cell} AND (g.gy + 2) * {cell}
            """
        ).fetchone()
        if not row or row[0] is None:
            return None
        x, y = row[0], row[1]
        lon, lat = connection.execute(
            f"""
            SELECT ST_X(p), ST_Y(p) FROM (
              SELECT ST_Transform(ST_Point({x}, {y}), 'EPSG:{epsg or 4026}',
                                  'OGC:CRS84') AS p
            )
            """
        ).fetchone()
        return float(lon), float(lat)
    except Exception as error:  # noqa: BLE001 - fall back to the header centre
        print(f"    dense_center failed ({error.__class__.__name__}), using header")
        return None
    finally:
        connection.close()


def choose(name: str, doc: dict, collection: Path) -> tuple[list[str], str]:
    """Framing arguments and a one-word reason, per the skill's strategy table."""
    bbox = doc["extent"]["spatial"]["bbox"][0]
    bbox_arg = ",".join(str(v) for v in bbox[:4])
    count = doc.get("table:row_count") or doc.get("geoparquet:feature_count") or 0
    geometry = (doc.get("geoparquet:geometry_type") or "").lower()
    is_polygon = "polygon" in geometry
    is_point_or_line = "point" in geometry or "line" in geometry

    if any(word in name for word in WHOLE_EXTENT):
        return ["--bbox", bbox_arg, "--size", str(SIZE), "--max-context", "99"], "A/whole"
    if is_polygon and count <= 50:
        return ["--bbox", bbox_arg, "--size", str(SIZE), "--max-context", "99"], "A/few"

    wants_window = count >= 5000 or (is_point_or_line and count >= 1000)
    if not wants_window:
        first = frame(["--bbox", bbox_arg, "--size", str(SIZE)])
        if (first["fill"] or 0) >= 0.4:
            # MAX_CONTEXT caps how far the short axis may grow, so a long thin
            # extent stops short of 3:2 and lands in the card as a portrait
            # sliver. Forcing the target costs context and buys the shape the
            # card is actually judged at.
            return (["--bbox", bbox_arg, "--size", str(SIZE),
                     "--max-context", "99"], "A/fill")
        wants_window = True

    header = frame(["--pmtiles", str(sorted(collection.glob("*.pmtiles"))[0])])
    overview = frame(["--bbox", bbox_arg, "--size", str(SIZE)])
    zoom = min(MAX_WINDOW_ZOOM,
               max(header["max_zoom"], math.ceil(overview["zoom"]) + 2))

    centre = dense_center(collection, doc.get("proj:epsg"))
    if centre is None:
        centre = (header["center"][0], header["center"][1])
    return (["--center", f"{centre[0]},{centre[1]}", "--zoom", str(zoom),
             "--size", str(SIZE)], f"B/z{zoom}")


def render(collection: Path, out: Path, bbox: str) -> str:
    fmt = "png" if out.suffix == ".png" else "jpeg"
    result = subprocess.run(
        ["bash", str(WORK / "render_one.sh"), str(collection), bbox, str(out),
         fmt, str(SIZE), "90"],
        capture_output=True, text=True, env={**os.environ, "WORK": str(WORK)},
    )
    return (result.stdout or result.stderr).strip().splitlines()[-1] if (
        result.stdout or result.stderr) else f"no output (rc={result.returncode})"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", action="append", default=[])
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    results = []
    for path in sorted(CATALOG.glob("*/collection.json")):
        name = path.parent.name
        if args.only and name not in args.only:
            continue
        collection = staging_dir(name)
        if collection is None:
            continue  # the 8 WMS reference collections; no tiles, no style
        if not (collection / "styles" / "default.json").exists():
            print(f"{name}: no style, skipped")
            continue

        doc = json.loads(path.read_text())
        href = thumbnail_href(doc)
        if href is None:
            print(f"{name}: no thumbnail asset, skipped")
            continue
        out = collection / href.lstrip("./")

        try:
            frame_args, reason = choose(name, doc, collection)
            framed = frame(frame_args)
        except Exception as error:  # noqa: BLE001
            print(f"{name}: framing failed: {error}")
            results.append((name, "FAIL-frame", ""))
            continue

        if args.dry_run:
            print(f"{name:44} {reason:9} aspect={framed['aspect']:<5} "
                  f"zoom={framed['zoom']:<6} fill={framed['fill']}")
            results.append((name, "dry", reason))
            continue

        line = render(collection, out, framed["bbox"])
        gate = next((p.split("=", 1)[1] for p in line.split()
                     if p.startswith("gate1=")), "?")
        print(f"{name:44} {reason:9} {gate:12} {line.split('bytes=')[-1].split()[0] if 'bytes=' in line else ''}")
        results.append((name, gate, reason))

    print()
    tally: dict[str, int] = {}
    for _, gate, _ in results:
        tally[gate] = tally.get(gate, 0) + 1
    print("gate1:", ", ".join(f"{k}={v}" for k, v in sorted(tally.items())))
    bad = [n for n, g, _ in results if g not in ("PASS", "dry")]
    if bad:
        print("needs attention:", ", ".join(bad))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
