#!/usr/bin/env python3
"""Build reference collections for the layers that cannot be mirrored.

147 layers on geodata.gov.md are visible over WMS and unavailable any other
way. WFS is disabled for the `midr`, `atlase`, and `rdgeografic` workspaces,
and WCS is disabled server-wide, so the 53 orthophoto layers and 12 terrain
layers can be looked at but not retrieved. The largest single loss is `midr`:
43 vector layers of national water and sanitation planning that exist only as
pictures.

Leaving them out would misrepresent the portal. Claiming to mirror them would
be worse. Each becomes a STAC item carrying a Web Map Link to the live
service and no data asset, which says plainly: this exists, here is where it
lives, and these bytes are not ours to give you.

The thumbnails are real. WMS renders images, so each collection's thumbnail is
a GetMap of its own first layer rather than a placeholder.

Usage:
    python3 tools/wms_refs.py --inventory <wms_only.json>
    python3 tools/wms_refs.py --inventory <path> --dry-run
"""

from __future__ import annotations

import argparse
import json
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CATALOG = REPO / "catalog"
BASE = "https://geodata.gov.md/geoserver"
WMS_ROOT = f"{BASE}/ows"
TIMEOUT = 90

# The run that produced this catalog. A mirror has to say when it last synced.
SYNCED_AT = "2026-08-16T00:00:00Z"

# Moldova, WGS84. Used for the GetMap thumbnails and as the reference bbox
# when a layer declares none.
COUNTRY_BBOX = [26.6, 45.4, 30.2, 48.5]

PORTOLAN = "https://schemas.portolan-sdi.org/portolan/v0.1.1/schema.json"
WEB_MAP_LINKS = "https://stac-extensions.github.io/web-map-links/v1.3.0/schema.json"
LANGUAGE = "https://stac-extensions.github.io/language/v1.0.0/schema.json"

WORKSPACE_TEXT = {
    "orthophoto": {
        "ro": "Ortofotoplanuri naționale",
        "ru": "Национальные ортофотопланы",
        "en": "National orthophotos",
        "why": "WCS is disabled server-wide, so the imagery cannot be retrieved at source resolution.",
    },
    "DTM": {
        "ro": "Model digital al terenului și umbriri",
        "ru": "Цифровая модель рельефа и отмывка",
        "en": "Digital terrain model and hillshades",
        "why": "WCS is disabled server-wide, so the elevation rasters cannot be retrieved.",
    },
    "midr": {
        "ro": "Planificarea alimentării cu apă și a canalizării (MIDR)",
        "ru": "Планирование водоснабжения и канализации (MIDR)",
        "en": "Water supply and sanitation planning (MIDR)",
        "why": "WFS is disabled for this workspace, so these vector layers cannot be downloaded.",
    },
    "atlase": {
        "ro": "Atlase tematice",
        "ru": "Тематические атласы",
        "en": "Thematic atlases",
        "why": "WFS is disabled for this workspace.",
    },
    "rdgeografic": {
        "ro": "Denumiri geografice",
        "ru": "Географические названия",
        "en": "Geographic names",
        "why": "WFS is disabled for this workspace.",
    },
    "maps": {
        "ro": "Hărți topografice și straturi rasterizate",
        "ru": "Топографические карты и растровые слои",
        "en": "Topographic maps and raster layers",
        "why": "These layers are published as rasters or layer groups and are not offered over WFS.",
    },
    "risk": {
        "ro": "Straturi de risc disponibile doar prin WMS",
        "ru": "Слои риска, доступные только через WMS",
        "en": "Risk layers available over WMS only",
        "why": "These layers are not offered over WFS even though the workspace has WFS enabled.",
    },
    "utilities": {
        "ro": "Rețele edilitare disponibile doar prin WMS",
        "ru": "Инженерные сети, доступные только через WMS",
        "en": "Utility layers available over WMS only",
        "why": "This layer is not offered over WFS even though the workspace has WFS enabled.",
    },
}


def getmap_url(layer: str, width: int = 600, height: int = 400) -> str:
    west, south, east, north = COUNTRY_BBOX
    query = urllib.parse.urlencode(
        {
            "service": "WMS",
            "version": "1.1.1",
            "request": "GetMap",
            "layers": layer,
            "styles": "",
            "srs": "EPSG:4326",
            "bbox": f"{west},{south},{east},{north}",
            "width": width,
            "height": height,
            "format": "image/png",
        }
    )
    return f"{WMS_ROOT}?{query}"


def fetch_thumbnail(layer: str, destination: Path) -> bool:
    try:
        with urllib.request.urlopen(getmap_url(layer), timeout=TIMEOUT) as response:
            body = response.read()
    except (urllib.error.URLError, OSError):
        return False
    # GeoServer reports failures as an XML ServiceException with a 200 status,
    # so the magic number is the only reliable check.
    if not body.startswith(b"\x89PNG"):
        return False
    destination.write_bytes(body)
    return True


def usable_bbox(bbox: list[float] | None) -> list[float]:
    """A declared bbox when it is really WGS84, the country box otherwise.

    Some layers declare projected metres inside EX_GeographicBoundingBox,
    which is WGS84 by definition. maps:moldova_400_000_2025_cut_300dpi_rgb
    reports a north latitude of 379402, so the declared value cannot be
    trusted without checking it.
    """
    if not bbox or len(bbox) != 4:
        return COUNTRY_BBOX
    west, south, east, north = bbox
    if not (-180 <= west <= 180 and -180 <= east <= 180):
        return COUNTRY_BBOX
    if not (-90 <= south <= 90 and -90 <= north <= 90):
        return COUNTRY_BBOX
    if south > north or west > east:
        return COUNTRY_BBOX
    return bbox


def build_item(layer: dict, workspace: str) -> dict:
    name = layer["name"]
    bbox = usable_bbox(layer["bbox"])
    return {
        "type": "Feature",
        "stac_version": "1.1.0",
        "stac_extensions": [WEB_MAP_LINKS],
        "id": name.replace(":", "_").replace(" ", "_").lower(),
        "collection": f"wms_{workspace.lower()}",
        "geometry": {
            "type": "Polygon",
            "coordinates": [
                [
                    [bbox[0], bbox[1]],
                    [bbox[2], bbox[1]],
                    [bbox[2], bbox[3]],
                    [bbox[0], bbox[3]],
                    [bbox[0], bbox[1]],
                ]
            ],
        },
        "bbox": bbox,
        "properties": {
            "title": layer["title"],
            "description": layer["abstract"] or layer["title"],
            "datetime": None,
            "start_datetime": "2007-01-01T00:00:00Z",
            "end_datetime": "2026-08-16T00:00:00Z",
        },
        "links": [
            {"rel": "collection", "href": "../collection.json", "type": "application/json"},
            {"rel": "parent", "href": "../collection.json", "type": "application/json"},
            {"rel": "root", "href": "../../catalog.json", "type": "application/json"},
            {
                "rel": "wms",
                "href": WMS_ROOT,
                "type": "image/png",
                "title": f"WMS service for {name}",
                "wms:layers": [name],
                # No wms:styles: an empty string is not a valid style name, and
                # the server's default style is expressed by omitting it.
                "wms:transparent": True,
            },
        ],
        "assets": {
            "preview": {
                "href": getmap_url(name),
                "type": "image/png",
                "title": f"WMS GetMap preview of {name}",
                "roles": ["overview"],
            }
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    inventory = json.loads(args.inventory.read_text())
    made = 0

    for workspace, layers in sorted(inventory.items()):
        text = WORKSPACE_TEXT.get(workspace)
        if text is None:
            print(f"SKIP {workspace}: no description written for this workspace")
            continue

        collection_id = f"wms_{workspace.lower()}"
        if args.dry_run:
            print(f"WOULD BUILD {collection_id}: {len(layers)} item(s)")
            made += 1
            continue

        directory = CATALOG / collection_id
        (directory / "items").mkdir(parents=True, exist_ok=True)

        thumbnail = None
        for layer in layers:
            if fetch_thumbnail(layer["name"], directory / "thumbnail.png"):
                thumbnail = layer["name"]
                break

        item_links = []
        for layer in layers:
            item = build_item(layer, workspace)
            path = directory / "items" / f"{item['id']}.json"
            path.write_text(json.dumps(item, indent=2, ensure_ascii=False) + "\n")
            item_links.append(
                {
                    "rel": "item",
                    "href": f"./items/{path.name}",
                    "type": "application/geo+json",
                    "title": layer["title"],
                }
            )

        note = (
            f"{text['why']} The layers are listed here with links to the live service so the "
            "catalog reflects what the portal actually holds, but no data is mirrored and no "
            "asset in this collection is downloadable."
        )
        description_en = (
            f"{text['en']}. {len(layers)} layers published by geodata.gov.md over WMS "
            f"only. {note}"
        )
        collection = {
            "type": "Collection",
            "stac_version": "1.1.0",
            "stac_extensions": [PORTOLAN, WEB_MAP_LINKS, LANGUAGE],
            "id": collection_id,
            "title": text["en"],
            "title:ro": text["ro"],
            "title:ru": text["ru"],
            "title:en": text["en"],
            # English is canonical for these reference collections, since the
            # WMS capabilities document titles them in English. It still needs
            # its own `description:en`: a reader asking for one language by tag
            # should not have to know which language the canonical field is in.
            "description": description_en,
            "description:en": description_en,
            "description:ro": (
                f"{text['ro']}. {len(layers)} straturi publicate de geodata.gov.md doar prin "
                "WMS. Serviciile sunt indicate prin legături, dar datele nu sunt oglindite."
            ),
            "description:ru": (
                f"{text['ru']}. {len(layers)} слоёв, публикуемых geodata.gov.md только через "
                "WMS. Приведены ссылки на службы, но данные не зеркалируются."
            ),
            "license": "CC-BY-4.0",
            "updated": SYNCED_AT,
            "extent": {
                "spatial": {"bbox": [COUNTRY_BBOX]},
                "temporal": {"interval": [["2007-01-01T00:00:00Z", None]]},
            },
            "providers": [
                {
                    "name": "Agenția Geodezie, Cartografie și Cadastru (AGCC)",
                    "roles": ["producer", "licensor"],
                    "url": "https://geodata.gov.md/",
                },
                {
                    "name": "Source Cooperative",
                    "roles": ["host"],
                    "url": "https://source.coop/nlebovits/moldova-geodata",
                },
            ],
            "links": [
                {"rel": "root", "href": "../catalog.json", "type": "application/json"},
                {"rel": "parent", "href": "../catalog.json", "type": "application/json"},
                {
                    "rel": "via",
                    "href": "https://geodata.gov.md/",
                    "type": "text/html",
                    "title": "geodata.gov.md \u2014 geoportalul na\u021bional (AGCC / \u00ce.S. INGEOCAD)",
                },
                {
                    "rel": "service",
                    "href": f"{WMS_ROOT}?service=WMS&version=1.3.0&request=GetCapabilities",
                    "type": "application/xml",
                    "title": "geodata.gov.md WMS capabilities",
                },
                *item_links,
            ],
            "assets": {},
        }

        if thumbnail:
            collection["assets"]["thumbnail"] = {
                "href": "./thumbnail.png",
                "type": "image/png",
                "title": f"WMS rendering of {thumbnail}",
                "roles": ["thumbnail"],
            }

        (directory / "collection.json").write_text(
            json.dumps(collection, indent=2, ensure_ascii=False) + "\n"
        )
        print(f"BUILT {collection_id}: {len(layers)} items, thumbnail={bool(thumbnail)}")
        made += 1

    print(f"\n{made} reference collection(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
