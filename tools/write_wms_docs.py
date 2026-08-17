#!/usr/bin/env python3
"""Write README.md and AGENTS.md for the WMS reference collections.

These eight collections are unlike every other one here: they hold no data.
WFS is disabled for the `midr`, `atlase`, and `rdgeografic` workspaces and WCS
is disabled server-wide, so 147 layers can be looked at and not retrieved. Each
appears as an item carrying a Web Map Link to the live service and nothing
downloadable.

They still need documentation, and arguably need it more than the data
collections do. A reader who lands on `wms_orthophoto` expecting 53 orthophoto
layers should learn in the first sentence that there are no bytes here and
where the bytes actually live, rather than working it out from an empty asset
list.

The generator for data collections cannot serve them: it profiles a Parquet
file that does not exist.

Usage:
    python3 tools/write_wms_docs.py
"""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CATALOG = REPO / "catalog"

WMS_ROOT = "https://geodata.gov.md/geoserver/ows"

WHY = {
    "wms_orthophoto": (
        "WCS is disabled across this server, so the imagery cannot be retrieved at "
        "source resolution by any means. These are the national orthophoto series: "
        "2007 at 20 cm, 2011 for Chișinău, 2016 nationally, 2020 for the centre, and "
        "2021 for the south."
    ),
    "wms_dtm": (
        "WCS is disabled across this server, so the elevation rasters cannot be "
        "retrieved. This covers the 5 m digital terrain model and its hillshades."
    ),
    "wms_midr": (
        "WFS is disabled for the `midr` workspace, so these vector layers cannot be "
        "downloaded. This is the largest single loss in the catalog: 43 layers of "
        "national water supply and sanitation planning, including hydrographic "
        "sub-basins, aqueducts, and treatment clusters."
    ),
    "wms_atlase": (
        "WFS is disabled for the `atlase` workspace. These are thematic atlas layers, "
        "including seismic zoning, pedological regions, and civil air routes."
    ),
    "wms_rdgeografic": (
        "WFS is disabled for the `rdgeografic` workspace, which holds geographic names."
    ),
    "wms_maps": (
        "These layers are published as rasters or as layer groups rather than as "
        "feature types, so WFS does not serve them even though the workspace has WFS "
        "enabled. They include the scanned topographic map series from 1:2 000 to "
        "1:50 000."
    ),
    "wms_risk": (
        "These layers are not offered over WFS even though the `risk` workspace has "
        "WFS enabled and its other layers are mirrored here."
    ),
    "wms_utilities": (
        "This layer is not offered over WFS even though the `utilities` workspace has "
        "WFS enabled and its other layers are mirrored here."
    ),
}


def readme(collection_id: str, doc: dict, items: int) -> str:
    return f"""# {doc['title:en']}

**This collection holds no downloadable data.** {items} layers are listed here
with links to the live service that publishes them.

{WHY[collection_id]}

## Ce este aici / Что здесь / What is here

**RO.** {doc['title:ro']}. {items} straturi publicate de geodata.gov.md doar
prin WMS. Colecția conține legături către serviciul activ, nu date descărcabile.

**RU.** {doc['title:ru']}. {items} слоёв, публикуемых geodata.gov.md только
через WMS. Коллекция содержит ссылки на действующую службу, а не загружаемые
данные.

**EN.** {doc['title:en']}. {items} layers published by geodata.gov.md over WMS
only. This collection carries links to the live service rather than data.

## Getting the imagery anyway

The service renders images on request. A `GetMap` call returns a picture of any
window, at any size you ask for, which is enough for a basemap or a visual
check but is not the underlying data:

```
{WMS_ROOT}?service=WMS&version=1.1.1&request=GetMap
  &layers=<layer name from an item>
  &srs=EPSG:4326&bbox=26.6,45.4,30.2,48.5
  &width=1200&height=800&format=image/png
```

The thumbnail on this collection was produced exactly that way.

To obtain the source data, approach the publisher: Agenția Geodezie,
Cartografie și Cadastru, with Î.S. INGEOCAD as technical operator. This catalog
has requested confirmation of licensing terms and has no separate arrangement
for the material behind these layers.

## Why it is listed at all

Omitting these layers would misrepresent what the portal holds. Listing them as
mirrored would be worse. Recording them as visible-but-unavailable is the only
honest option, and it tells a reader where to look next.

See
[known-issues.md](https://github.com/nlebovits/moldova-geodata/blob/main/docs/known-issues.md)
for the full account of what this catalog could not retrieve.
"""


def agents(collection_id: str, doc: dict, items: int) -> str:
    return f"""# AGENTS.md — {doc['title:en']}

**Do not write a query against this collection.** It contains no Parquet, no
COG, and no downloadable asset of any kind. {items} items each carry a Web Map
Link and a preview URL, and nothing else.

## Why there is no data

{WHY[collection_id]}

## What the items do carry

Each item has:

- a `wms` link with the layer name in `wms:layers`, pointing at
  `{WMS_ROOT}`
- a `preview` asset whose href is a `GetMap` request returning a PNG
- a bounding box, taken from the service's own declaration where it was usable

The collection's `thumbnail` asset is one of its item thumbnails, promoted
because it carries the most visual variation. The asset's `description` names
the layer it came from. A national collection may therefore be pictured by a
single town, which is a limit of the source rather than a claim about coverage.

## Using these layers

The only access is rendering. A `GetMap` request returns an image of a window
you specify; there is no request that returns features or pixels as data.

```python
import urllib.parse, urllib.request

params = {{
    "service": "WMS", "version": "1.1.1", "request": "GetMap",
    "layers": "<layer name from an item>",
    "srs": "EPSG:4326",
    "bbox": "26.6,45.4,30.2,48.5",
    "width": 1200, "height": 800,
    "format": "image/png",
}}
url = "{WMS_ROOT}?" + urllib.parse.urlencode(params)
urllib.request.urlretrieve(url, "preview.png")
```

Two cautions. The service reports failures as an XML `ServiceException` with
HTTP 200, so check that the response begins with the PNG magic number rather
than trusting the status code. And bounding boxes for `GetMap` here are in
WGS84 in `x,y` order, unlike the WFS on the same server, which requires `y,x`
for its URN-form CRS.

## Related collections

The data collections in this catalog are all EPSG:4026 GeoParquet with real
assets. If you want data rather than pictures, use those. The catalog's
[AGENTS.md](../AGENTS.md) lists them.
"""


def main() -> int:
    written = 0
    for path in sorted(CATALOG.glob("wms_*/collection.json")):
        collection_id = path.parent.name
        if collection_id not in WHY:
            print(f"skipping {collection_id}: no description written for it")
            continue
        doc = json.loads(path.read_text())
        items = sum(1 for link in doc.get("links", []) if link.get("rel") == "item")

        (path.parent / "README.md").write_text(readme(collection_id, doc, items))
        (path.parent / "AGENTS.md").write_text(agents(collection_id, doc, items))

        links = [
            link
            for link in doc["links"]
            if link.get("rel") not in {"describedby", "agents"}
        ]
        links.append(
            {"rel": "describedby", "href": "./README.md", "type": "text/markdown",
             "title": "Collection README"}
        )
        links.append(
            {"rel": "agents", "href": "./AGENTS.md", "type": "text/markdown",
             "title": "Collection agent guide"}
        )
        doc["links"] = links
        path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")

        print(f"  {collection_id}: README, AGENTS.md, and both links")
        written += 1

    print(f"\n{written} reference collection(s) documented")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
