#!/usr/bin/env python3
"""Check every extracted layer against the server's own feature count.

A WFS server that caps a response returns a short answer rather than an error,
so a truncated layer looks exactly like a small one. This asks the server for
`resultType=hits`, which returns `numberMatched` without any features, and
compares it to the rows actually written.

This matters more than usual here. Auto-tiling, which exists to defeat those
caps, segfaults on this server, so extraction runs with `--no-auto-tile` and
paging alone. That is the right call only if the counts prove it.

A mismatch is reported, never fixed silently.

Usage:
    python3 tools/verify_counts.py
    python3 tools/verify_counts.py --workspace maps
"""

from __future__ import annotations

import argparse
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import duckdb

REPO = Path(__file__).resolve().parent.parent
STAGING = REPO / "staging"
BASE = "https://geodata.gov.md/geoserver"
TIMEOUT = 120
MATCHED = re.compile(rb'numberMatched="(\d+)"')


def source_layer(collection_dir: Path) -> str | None:
    doc = json.loads((collection_dir / "collection.json").read_text())
    for link in doc.get("links", []):
        if link.get("rel") != "via":
            continue
        params = urllib.parse.parse_qs(urllib.parse.urlparse(link["href"]).query)
        for key in ("typename", "typeNames", "typenames"):
            if key in params:
                return params[key][0]
    return None


def remote_count(layer: str) -> int | None:
    """`numberMatched` for a layer, or None when the server will not say.

    The layer inventory is unstable on this server, so a layer that answered a
    moment ago can return "Feature type unknown" now. That is reported rather
    than retried into a wrong answer.
    """
    workspace = layer.split(":")[0]
    query = urllib.parse.urlencode(
        {
            "service": "WFS",
            "version": "2.0.0",
            "request": "GetFeature",
            "typeNames": layer,
            "resultType": "hits",
        }
    )
    try:
        with urllib.request.urlopen(f"{BASE}/{workspace}/wfs?{query}", timeout=TIMEOUT) as r:
            body = r.read()
    except (urllib.error.URLError, OSError):
        return None
    match = MATCHED.search(body)
    return int(match.group(1)) if match else None


def local_count(collection_dir: Path) -> int | None:
    files = sorted(collection_dir.glob("*.parquet"))
    if not files:
        return None
    # A fresh connection per call: the module-level default is shared state and
    # these run on a thread pool, which fails as "unsuccessful or closed
    # pending query result" on whichever thread loses the race.
    connection = duckdb.connect()
    try:
        total = 0
        for path in files:
            total += connection.execute(
                "SELECT count(*) FROM read_parquet(?)", [str(path)]
            ).fetchone()[0]
        return total
    finally:
        connection.close()


def check(collection_dir: Path) -> tuple[str, str, int | None, int | None]:
    layer = source_layer(collection_dir)
    if layer is None:
        return collection_dir.name, "no-via-link", None, None
    remote = remote_count(layer)
    local = local_count(collection_dir)
    if local is None:
        status = "NO DATA"
    elif remote is None:
        status = "SERVER SILENT"
    elif remote == local:
        status = "ok"
    elif local < remote:
        status = "SHORT"
    else:
        status = "OVER"
    return layer, status, remote, local


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", help="limit to one workspace directory")
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args()

    root = STAGING / args.workspace if args.workspace else STAGING
    collections = sorted(
        p.parent for p in root.rglob("collection.json") if ".portolan" not in p.parts
    )
    if not collections:
        print(f"no collections under {root}")
        return 1

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(check, collections))

    bad = [r for r in results if r[1] != "ok"]
    for layer, status, remote, local in results:
        if status != "ok":
            print(f"  {status:<14} {layer}  server={remote} local={local}")

    print(f"\n{len(results) - len(bad)}/{len(results)} layers match the server count")
    if bad:
        print(f"{len(bad)} need attention")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
