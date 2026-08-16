#!/usr/bin/env python3
"""Fetch each layer's SLD from geodata.gov.md and store it beside the collection.

The Portolan CLI converts a source SLD into a MapLibre style and then discards
the original. The publisher's own cartography is evidence for the colors this
catalog ships, so the original is worth keeping as an asset.

The GeoServer REST API answers 401, but WMS 1.1.1 GetStyles is open and returns
the SLD for a named layer. Output goes to
``<collection>/sources/<layer>.sld`` and is registered as an asset with the
``metadata`` role.

Usage:
    python3 tools/fetch_slds.py staging/            # fetch and register
    python3 tools/fetch_slds.py staging/ --dry-run  # report only
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "https://geodata.gov.md/geoserver"
TIMEOUT = 60
SLD_TYPE = "application/vnd.ogc.sld+xml"


def layer_of(collection_dir: Path) -> str | None:
    """The `workspace:layer` name a collection was extracted from.

    Read from the `via` link the extractor writes, which carries the typename
    as a query parameter. Returns None when the link is missing or shaped
    differently, so a hand-made collection is skipped rather than guessed at.
    """
    doc = json.loads((collection_dir / "collection.json").read_text())
    for link in doc.get("links", []):
        if link.get("rel") != "via":
            continue
        query = urllib.parse.urlparse(link["href"]).query
        params = urllib.parse.parse_qs(query)
        for key in ("typename", "typeNames", "typenames"):
            if key in params:
                return params[key][0]
    return None


def fetch_sld(layer: str) -> bytes:
    workspace = layer.split(":")[0]
    query = urllib.parse.urlencode(
        {
            "service": "WMS",
            "version": "1.1.1",
            "request": "GetStyles",
            "layers": layer,
        }
    )
    url = f"{BASE}/{workspace}/wms?{query}"
    with urllib.request.urlopen(url, timeout=TIMEOUT) as response:
        body = response.read()
    if b"<StyledLayerDescriptor" not in body and b"<sld:StyledLayerDescriptor" not in body:
        raise ValueError(f"not an SLD document ({len(body)} bytes)")
    return body


def register(collection_dir: Path, layer: str, sld_path: Path) -> None:
    """Add the SLD to the collection's assets, keyed `sources/<leaf>`."""
    path = collection_dir / "collection.json"
    doc = json.loads(path.read_text())
    leaf = layer.split(":")[-1]
    doc.setdefault("assets", {})[f"sources/{leaf}.sld"] = {
        "href": f"./sources/{sld_path.name}",
        "type": SLD_TYPE,
        "title": f"Source SLD for {layer}, from the geodata.gov.md GeoServer",
        "roles": ["metadata", "style-source"],
    }
    path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="directory holding extracted workspaces")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    collections = sorted(p.parent for p in args.root.rglob("collection.json"))
    if not collections:
        print(f"no collections under {args.root}", file=sys.stderr)
        return 1

    fetched = skipped = failed = 0
    for collection_dir in collections:
        layer = layer_of(collection_dir)
        if layer is None:
            print(f"SKIP {collection_dir.name}: no via link with a typename")
            skipped += 1
            continue

        if args.dry_run:
            print(f"WOULD FETCH {layer} -> {collection_dir.name}/sources/")
            fetched += 1
            continue

        try:
            body = fetch_sld(layer)
        except (urllib.error.URLError, ValueError, OSError) as exc:
            print(f"FAIL {layer}: {exc}")
            failed += 1
            continue

        sources = collection_dir / "sources"
        sources.mkdir(exist_ok=True)
        sld_path = sources / f"{layer.split(':')[-1]}.sld"
        sld_path.write_bytes(body)
        register(collection_dir, layer, sld_path)
        print(f"OK   {layer} ({len(body)} bytes)")
        fetched += 1

    print(f"\nfetched={fetched} skipped={skipped} failed={failed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
