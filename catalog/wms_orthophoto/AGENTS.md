# AGENTS.md — National orthophotos

**Do not write a query against this collection.** It contains no Parquet, no
COG, and no downloadable asset of any kind. 53 items each carry a Web Map
Link and a preview URL, and nothing else.

## Ce este / Что это / What this is

**RO.** Ortofotoplanuri naționale. 53 straturi publicate de geodata.gov.md
doar prin WMS. Serviciile sunt indicate prin legături, dar datele nu sunt
oglindite. Secțiunile de mai jos — interogări, schemă, note — sunt în engleză.

**RU.** Национальные ортофотопланы. 53 слоёв, публикуемых geodata.gov.md
только через WMS. Приведены ссылки на службы, но данные не зеркалируются.
Разделы ниже — запросы, схема, примечания — на английском языке.

**EN.** National orthophotos. 53 layers published by geodata.gov.md over WMS
only. WCS is disabled server-wide, so the imagery cannot be retrieved at
source resolution. The layers are listed here with links to the live service
so the catalog reflects what the portal actually holds, but no data is
mirrored and no asset in this collection is downloadable. The sections below —
queries, schema, notes — are in English.

## Why there is no data

WCS is disabled across this server, so the imagery cannot be retrieved at source resolution by any means. These are the national orthophoto series: 2007 at 20 cm, 2011 for Chișinău, 2016 nationally, 2020 for the centre, and 2021 for the south.

## What the items do carry

Each item has:

- a `wms` link with the layer name in `wms:layers`, pointing at
  `https://geodata.gov.md/geoserver/ows`
- a `preview` asset whose href is a `GetMap` request returning a PNG
- a bounding box, taken from the service's own declaration where it was usable

The collection's `thumbnail` asset is a rendering of its first layer, fetched
from the same service.

## Using these layers

The only access is rendering. A `GetMap` request returns an image of a window
you specify; there is no request that returns features or pixels as data.

```python
import urllib.parse, urllib.request

params = {
    "service": "WMS", "version": "1.1.1", "request": "GetMap",
    "layers": "<layer name from an item>",
    "srs": "EPSG:4326",
    "bbox": "26.6,45.4,30.2,48.5",
    "width": 1200, "height": 800,
    "format": "image/png",
}
url = "https://geodata.gov.md/geoserver/ows?" + urllib.parse.urlencode(params)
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
