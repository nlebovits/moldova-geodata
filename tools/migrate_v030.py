#!/usr/bin/env python3
"""Bring the published catalog metadata up to Portolan v0.3.0 (rashid 0.5.2).

Idempotent. Run from the repository root:

    python3 tools/migrate_v030.py

Each fix names the rule that forced it.

* PTL-CNF-005: declare the Portolan v0.3.0 schema URI on every object.
* PORTO-CORE-082/083 (PTL-AST-007/008): the eight WMS-only collections held
  no data, only links to the live geodata.gov.md WMS. They are removed from
  the catalog. tools/publish.py prunes them from the bucket.
* PTL-PRO-003: each subcatalog of a mirror carries `updated`, the time of
  the last sync from source. That is the root's value, because every
  collection was extracted in the same 2026-08-16 harvest.
* PTL-AST-007/009: cadastru/terenuri declared its PMTiles as the data asset.
  The GeoParquet was published beside it but never registered. Size and
  checksum below were measured from the published object on 2026-12-15.
* PTL-PRT-002 (PORTO-FMT-064): the base map's partition:glob used https,
  which cannot be listed. It now uses the bucket's s3 URL, which lists
  anonymously.
* PTL-AST-010: every asset gets a description, and slug-derived asset titles
  are replaced with ones built from the collection title.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog"

SCHEMA = "https://schemas.portolan-sdi.org/portolan/v0.3.0/schema.json"
OLD_SCHEMAS = {
    f"https://schemas.portolan-sdi.org/portolan/v{v}/schema.json"
    for v in ("0.1.0", "0.1.1", "0.1.2", "0.2.0")
}
REMOVED_SUBCATALOGS = ("wms",)

TERENURI = {
    "href": "./cadastru_data_terenuri.parquet",
    "type": "application/vnd.apache.parquet",
    "file:size": 432481838,
    "file:checksum": "1220d0f1375f2fdb265a3605d5856831d1cd6619125172049d3f3964bc12316642d2",
}

S3_BASE = "s3://us-west-2.opendata.source.coop/nlebovits/moldova-geodata/"
HTTPS_BASE = "https://data.source.coop/nlebovits/moldova-geodata/"


def load(path: Path) -> dict:
    return json.loads(path.read_text())


def dump(path: Path, doc: dict) -> None:
    path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")


def set_schema(doc: dict) -> None:
    exts = [e for e in doc.get("stac_extensions", []) if e not in OLD_SCHEMAS]
    if SCHEMA not in exts:
        exts.insert(0, SCHEMA)
    doc["stac_extensions"] = exts


def describe(doc: dict) -> None:
    """Give each asset a title and description (PTL-AST-010)."""
    name = doc.get("title:en") or doc.get("title") or doc["id"]
    for key, asset in (doc.get("assets") or {}).items():
        roles = set(asset.get("roles", []))
        mtype = asset.get("type", "")
        title = desc = None
        if "data" in roles and "parquet" in mtype:
            title = f"{name} (GeoParquet)"
            desc = (f"{name} as GeoParquet in the source CRS, MOLDREF99 / "
                    "Moldova TM (EPSG:4026), Hilbert-ordered with a bbox column.")
        elif "visual" in roles and "pmtiles" in mtype:
            title = f"{name} (vector tiles)"
            desc = f"{name} as PMTiles vector tiles in Web Mercator, for map display."
        elif "thumbnail" in roles:
            title = f"{name} (thumbnail)"
            desc = f"Preview image of {name}, rendered with the default style."
        elif "style" in roles:
            desc = (f"MapLibre style for {name}, converted from the publisher's "
                    "GeoServer SLD where one exists.")
        elif "legend" in roles:
            desc = (f"Legend for {name}, from the publisher's WMS "
                    "GetLegendGraphic response.")
        elif "documentation" in roles:
            title = f"{name} (README)"
            desc = f"Readme for {name}: what the data is, where it came from, and its limits."
        elif "style-source" in roles:
            desc = f"The publisher's original SLD for {name}, kept as the source of the MapLibre style."
        if title and (not asset.get("title") or "_" in asset["title"]):
            asset["title"] = title
        if desc and not asset.get("description"):
            asset["description"] = desc


def main() -> None:
    root_path = CATALOG / "catalog.json"
    root = load(root_path)
    set_schema(root)
    removed = {f"./{s}/catalog.json" for s in REMOVED_SUBCATALOGS}
    root["links"] = [link for link in root["links"]
                     if not (link["rel"] == "child" and link["href"] in removed)]
    dump(root_path, root)
    updated = root["updated"]

    for sub in REMOVED_SUBCATALOGS:
        if (CATALOG / sub).exists():
            shutil.rmtree(CATALOG / sub)

    for path in sorted(CATALOG.glob("*/catalog.json")):
        doc = load(path)
        set_schema(doc)
        doc.setdefault("updated", updated)
        dump(path, doc)

    for path in sorted(CATALOG.glob("*/*/collection.json")):
        doc = load(path)
        set_schema(doc)

        if doc["id"] == "cadastru/terenuri":
            data = doc["assets"]["cadastru_data_terenuri"]
            data.update(TERENURI)
        # 64 of 67 collections set this to the data asset's size. Two did not:
        # terenuri, whose data asset was the PMTiles, and cladiri, 2,978 bytes
        # off its own data asset.
        if doc["id"] in ("cadastru/terenuri", "cadastru/cladiri"):
            data = next(a for a in doc["assets"].values() if "data" in a.get("roles", []))
            doc["portolan:total_size_bytes"] = data["file:size"]

        glob = doc.get("partition:glob")
        if isinstance(glob, str) and glob.startswith(HTTPS_BASE):
            doc["partition:glob"] = S3_BASE + glob[len(HTTPS_BASE):]

        describe(doc)
        dump(path, doc)

        for item_path in sorted((path.parent / "items").glob("*.json")):
            item = load(item_path)
            set_schema(item)
            describe(item)
            dump(item_path, item)


if __name__ == "__main__":
    main()
