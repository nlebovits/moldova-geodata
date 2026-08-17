# Water supply and sanitation planning (MIDR)

**This collection holds no downloadable data.** 43 layers are listed here
with links to the live service that publishes them.

WFS is disabled for the `midr` workspace, so these vector layers cannot be downloaded. This is the largest single loss in the catalog: 43 layers of national water supply and sanitation planning, including hydrographic sub-basins, aqueducts, and treatment clusters.

## Ce este aici / Что здесь / What is here

**RO.** Planificarea alimentării cu apă și a canalizării (MIDR). 43 straturi publicate de geodata.gov.md doar
prin WMS. Colecția conține legături către serviciul activ, nu date descărcabile.

**RU.** Планирование водоснабжения и канализации (MIDR). 43 слоёв, публикуемых geodata.gov.md только
через WMS. Коллекция содержит ссылки на действующую службу, а не загружаемые
данные.

**EN.** Water supply and sanitation planning (MIDR). 43 layers published by geodata.gov.md over WMS
only. This collection carries links to the live service rather than data.

## Getting the imagery anyway

The service renders images on request. A `GetMap` call returns a picture of any
window, at any size you ask for, which is enough for a basemap or a visual
check but is not the underlying data:

```
https://geodata.gov.md/geoserver/ows?service=WMS&version=1.1.1&request=GetMap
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

## License

Published under **CC-BY-4.0**, attributed to the Agenția Geodezie, Cartografie
și Cadastru (AGCC), with Î.S. INGEOCAD as technical operator. The source
service declares `Fees: NONE` and `AccessConstraints: NONE` and publishes no
license text, so CC-BY-4.0 is this catalog's assertion rather than AGCC's.

That applies to the metadata in this collection. The layers it points at are
served by AGCC directly and this catalog makes no claim over them.
