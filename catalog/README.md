# Date geospațiale naționale ale Republicii Moldova

A curated, cloud-native selection from Moldova's national geoportal,
[geodata.gov.md](https://geodata.gov.md), published as GeoParquet and PMTiles.

Metadata is in Romanian, Russian, and English. Romanian is authoritative.

**This is not an official publication of AGCC.** See
[Licensing](#license) before you rely on the terms.

---

## Ce conține / Что содержит / What is here

**RO.** Straturi vectoriale extrase din geoportalul național prin WFS 2.0.0:
parcele cadastrale, clădiri, adrese, unități administrativ-teritoriale, harta
topografică de bază 2017, acoperirea terenurilor CORINE pentru 2000, 2018 și
2023, fondul silvic de stat, modelele de inundații, rețelele de apă și
canalizare și rețeaua geodezică națională. Datele păstrează sistemul de
coordonate sursă, MOLDREF99 / Moldova TM (EPSG:4026).

**RU.** Векторные слои, извлечённые из национального геопортала через WFS
2.0.0: кадастровые участки, здания, адреса, административно-территориальные
единицы, топографическая базовая карта 2017 года, земельный покров CORINE за
2000, 2018 и 2023 годы, государственный лесной фонд, модели затопления, сети
водоснабжения и канализации, национальная геодезическая сеть. Данные сохранены
в исходной системе координат MOLDREF99 / Moldova TM (EPSG:4026).

**EN.** Vector layers extracted from the national geoportal over WFS 2.0.0:
cadastral parcels, buildings, addresses, administrative units, the 2017
topographic base map, CORINE land cover for 2000, 2018, and 2023, the state
forest fund, flood models, water and sewer networks, and the national geodetic
network. Data keeps the source coordinate system, MOLDREF99 / Moldova TM
(EPSG:4026).

## A curated selection, not a mirror

The portal publishes more than this catalog carries, and the difference is
deliberate.

Two large groups are left out. The contour label layers hold 12.4 million
points whose columns are a position, a rotation angle, a font size, and an
elevation written as text. They instruct a renderer rather than describe the
ground, and the elevation they carry is already in the contour lines and the
terrain model. The 2011 linemap is the earlier edition of survey work the 2017
base map supersedes.

The 2017 base map arrives as one collection rather than ninety. The source
publishes it split by feature class, so that veranda, chimney edge, brick wall,
and roof outline are each their own layer, sharing one schema and differing
only in what they contain. Here they are a single collection with a
`layer_name` column.

Every layer the portal publishes is listed in
[`docs/layer-inventory.json`](https://github.com/nlebovits/moldova-geodata/blob/main/docs/layer-inventory.json)
with its status and the reason.

## What cannot be mirrored

The eight `wms_*` collections list 147 layers that the portal serves only as
images. WFS is switched off for the `midr`, `atlase`, and `rdgeografic`
workspaces, and WCS is switched off across the server, so the national
orthophotos, the terrain model, and 43 layers of water and sanitation planning
can be viewed and not retrieved.

Those collections carry links to the live service and thumbnails rendered from
it. They hold no downloadable data.

## Coordinate system

Everything is in **MOLDREF99 / Moldova TM (EPSG:4026)**: projected, metric, and
the source's own. It is not reprojected, because a consumer who needs native
coordinates cannot recover them from a reprojected file.

Coordinates are metres. `ST_Area` returns square metres directly. A spatial
predicate against a WGS84 envelope will silently match nothing unless you
transform first. The PMTiles are Web Mercator, because tiles must be.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

-- Buildings per raion, both sides in the native CRS
SELECT u.name, count(*) AS buildings
FROM read_parquet(
  'https://data.source.coop/nlebovits/moldova-geodata/'
  || 'cadastru_data_cladiri/cadastru_data_cladiri.parquet') b
JOIN read_parquet(
  'https://data.source.coop/nlebovits/moldova-geodata/'
  || 'cadastru_data_uat2/cadastru_data_uat2.parquet') u
  ON ST_Within(ST_Centroid(b.geometry), u.geometry)
GROUP BY u.name
ORDER BY buildings DESC;
```

[AGENTS.md](AGENTS.md) has the join keys, the quirks that produce silently
wrong answers, and more worked queries.

## License

Published under **CC-BY-4.0**, attributed to the Agenția Geodezie, Cartografie
și Cadastru (AGCC), with Î.S. INGEOCAD as technical operator.

The source service declares `Fees: NONE` and `AccessConstraints: NONE` and
publishes no license text anywhere: not on the portal, not in its metadata, not
in its catalog records. **CC-BY-4.0 is this catalog's assertion, not AGCC's.**
Written confirmation has been requested, and the license here will be corrected
if AGCC states different terms.

The INDS logo identifies the national spatial data infrastructure the source
portal belongs to. It does not indicate that AGCC endorses this catalog.

## Provenance and corrections

Extracted 2026-08-16 from workspace-scoped WFS 2.0.0 endpoints. Every published
layer was checked against the server's own feature count.

Read
[known-issues.md](https://github.com/nlebovits/moldova-geodata/blob/main/docs/known-issues.md)
before trusting any number here. It records what the source gets wrong,
including that the server answers from several backends that disagree with each
other about which layers exist.

Metadata lives at
[github.com/nlebovits/moldova-geodata](https://github.com/nlebovits/moldova-geodata).
Corrections are welcome as pull requests, including to the Romanian, Russian,
and English term table.
