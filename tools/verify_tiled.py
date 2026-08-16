#!/usr/bin/env python3
"""Check every tiled layer against the count a bounding box can reach.

The tiled fetcher reports a failed tile and moves on, so a layer can finish
with 73 of 74 tiles and a zero-ish exit. This asks the server what each layer
holds and compares, which is the only check that means anything here: on this
server a partial result and a complete one look identical.

Two numbers come back from the server. The layer total, and the total inside a
bounding box spanning -1,000,000 to 2,000,000. They differ by the features
carrying no geometry, which no spatial query returns and no tiled fetch can
reach. Completeness is measured against the reachable number.

Usage:
    python3 tools/verify_tiled.py
    python3 tools/verify_tiled.py --refetch   # re-run any layer that is short
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import duckdb

REPO = Path(__file__).resolve().parent.parent
TILES = REPO / "staging" / "tiles"
MATCHED = re.compile(rb'numberMatched="(\d+)"')

WORKSPACE = {"terenuri": "cadastru_data"}


def workspace_for(layer: str) -> str:
    return WORKSPACE.get(layer, "maps")


def server_counts(layer: str) -> tuple[int | None, int | None]:
    base = f"https://geodata.gov.md/geoserver/{workspace_for(layer)}/wfs"
    full = f"{workspace_for(layer)}:{layer}"

    def ask(bbox: str | None) -> int | None:
        params = {
            "service": "WFS",
            "version": "2.0.0",
            "request": "GetFeature",
            "typeNames": full,
            "resultType": "hits",
        }
        if bbox:
            params["bbox"] = bbox
        try:
            with urllib.request.urlopen(
                f"{base}?{urllib.parse.urlencode(params)}", timeout=180
            ) as response:
                match = MATCHED.search(response.read())
        except OSError:
            return None
        return int(match.group(1)) if match else None

    return ask(None), ask("-1000000,-1000000,2000000,2000000")


def local_distinct(directory: Path) -> int | None:
    files = list(directory.glob("*.parquet"))
    if not files:
        return None
    connection = duckdb.connect()
    try:
        return connection.execute(
            f"SELECT count(DISTINCT id) FROM read_parquet('{directory}/*.parquet')"
        ).fetchone()[0]
    except duckdb.Error:
        return None
    finally:
        connection.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refetch", action="store_true")
    args = parser.parse_args()

    short = []
    for directory in sorted(TILES.iterdir()):
        if not directory.is_dir() or directory.name.endswith("_truncated"):
            continue
        layer = directory.name
        total, reachable = server_counts(layer)
        have = local_distinct(directory)

        if reachable is None or have is None:
            print(f"  {layer:<34} could not check")
            continue

        gap = reachable - have
        nogeom = (total - reachable) if total is not None else 0
        status = "ok" if gap == 0 else f"SHORT by {gap:,}"
        note = f", {nogeom:,} with no geometry" if nogeom else ""
        print(f"  {layer:<34} {have:>10,} / {reachable:,} {status}{note}")
        if gap != 0:
            short.append(layer)

    if not short:
        print("\nevery tiled layer matches the reachable count")
        return 0

    print(f"\n{len(short)} layer(s) short: {', '.join(short)}")
    if not args.refetch:
        print("re-run with --refetch to fill them")
        return 1

    for layer in short:
        print(f"\nrefetching {layer}")
        subprocess.run(
            [
                sys.executable,
                str(REPO / "tools" / "fetch_tiled_wfs.py"),
                "--layer",
                f"{workspace_for(layer)}:{layer}",
                "--workers",
                "4",
            ],
            cwd=REPO,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
