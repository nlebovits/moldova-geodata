# AGENTS.md — Date geospațiale naționale ale Republicii Moldova / Национальные геопространственные данные Республики Молдова / National geospatial data of the Republic of Moldova

Guidance for AI agents and automated clients working with this catalog.

## Ce este / Что это / What this is

**RO.** O selecție curatorială din geoportalul național al Republicii Moldova,
geodata.gov.md, operat de Î.S. INGEOCAD pentru Agenția Geodezie, Cartografie și
Cadastru. 75 de colecții: 67 cu date în GeoParquet și 8 de referință, care
trimit la servicii WMS fără date descărcabile. Toate coordonatele sunt în
MOLDREF99 / Moldova TM (EPSG:4026), proiectate, în metri. Româna este limba
autoritativă; rusa și engleza sunt traduceri derivate. Secțiunile de mai jos —
interogări, scheme, chei de îmbinare — sunt în engleză.

**RU.** Кураторская выборка из национального геопортала Республики Молдова
geodata.gov.md, которым управляет Î.S. INGEOCAD для Агентства геодезии,
картографии и кадастра. 75 коллекций: 67 с данными в GeoParquet и 8
справочных, ссылающихся на службы WMS без загружаемых данных. Все координаты —
в MOLDREF99 / Moldova TM (EPSG:4026), проекционные, в метрах. Румынский —
авторитетный язык; русский и английский являются производными переводами.
Разделы ниже — запросы, схемы, ключи связи — на английском языке.

**EN.** A curated selection from Moldova's national geoportal,
geodata.gov.md, run by Î.S. INGEOCAD for the Agenția Geodezie, Cartografie și
Cadastru. 75 collections: 67 carrying GeoParquet data and 8 reference
collections that link WMS services with nothing downloadable. Every coordinate
is MOLDREF99 / Moldova TM (EPSG:4026), projected, in metres. Romanian is
authoritative; Russian and English are derived translations. The sections
below — queries, schemas, join keys — are in English.

**One rule survives every edit to this file.** Every claim here is either quoted
from a source or measured from the data. If you cannot point at where a fact
came from, it does not belong in this file. An agent acting on an invented join
key or an invented column name produces a confident wrong answer, and nothing
downstream catches it.

## What this catalog holds

A curated selection from Moldova's national geoportal,
[geodata.gov.md](https://geodata.gov.md), run by Î.S. INGEOCAD for the Agenția
Geodezie, Cartografie și Cadastru (AGCC).

Public root: `https://data.source.coop/nlebovits/moldova-geodata/catalog.json`

Read [known-issues.md](https://github.com/nlebovits/moldova-geodata/blob/main/docs/known-issues.md)
before trusting any number here. It records what the source gets wrong, what
this catalog leaves out, and why.

### Data collections

| Group | What |
|---|---|
| `cadastru_data_*` | Cadastral parcels, buildings, addresses, streets, cadastral sectors, and the two levels of administrative unit |
| `maps_base_map_2017` | The 2017 topographic base map, merged from 90 source layers |
| `maps_*` | Thematic layers from the 1:50 000 map: hydrography, roads, railways, landuse, borders |
| `corine_*` | CORINE land cover for 2000, 2018, and 2023, plus the change layers |
| `moldsilva_*` | State forest fund, principal tree species, management boundaries, pest control |
| `risk_*` | Flood extents at 1%, 0.5%, and 0.1% annual probability, and dam-break scenarios |
| `rgn_*` | National geodetic network, orders 0, 1, and 2 |
| `utilities_*` | Water and sewer networks |
| `caroiaj_*` | Map grids in several projections |
| `primaria_chisinau_*` | Chișinău historic core and built fund |

### Reference collections carry no data

The eight `wms_*` collections list layers this catalog **cannot** mirror,
because WFS is disabled for their workspaces or WCS is disabled server-wide.
Their items carry Web Map Links to the live service and no downloadable asset.
`wms_orthophoto` and `wms_dtm` are imagery and terrain; `wms_midr` is 43 layers
of water and sanitation planning.

Do not write a query against a `wms_*` collection. There are no bytes to read.

## The coordinate system will cost you if you ignore it

Every GeoParquet here is in **MOLDREF99 / Moldova TM, EPSG:4026**: projected,
in metres, and the source's own system. It is deliberately not reprojected,
because a consumer who needs native coordinates cannot recover them from a
reprojected file.

Consequences:

- Coordinates are metres, not degrees. An `ST_Within` against a WGS84 envelope
  silently returns nothing.
- `ST_Area` and `ST_Length` return square metres and metres directly, with no
  conversion.
- To join against WGS84 data, transform explicitly.

```sql
INSTALL spatial; LOAD spatial;

-- Native: areas in square metres, no conversion
SELECT gid, ST_Area(geometry) AS area_m2
FROM read_parquet('cadastru_data_terenuri/*.parquet')
LIMIT 5;

-- To WGS84, when joining against lat/lon data.
-- Name OGC:CRS84, not EPSG:4326. They are the same datum with different
-- declared axis orders, and DuckDB honours the authority order: a transform
-- naming EPSG:4326 returns (latitude, longitude) with no warning. GeoParquet
-- defaults to CRS84 precisely to avoid this.
SELECT ST_Transform(geometry, 'EPSG:4026', 'OGC:CRS84') AS geom_wgs84
FROM read_parquet('cadastru_data_uat2/cadastru_data_uat2.parquet');

-- Or set it once per connection, which is what geoparquet-io does:
-- SET geometry_always_xy = true;
```

The PMTiles are Web Mercator, because tiles have to be. That reprojection is in
the tiles only.

## Use the bbox column, because DuckDB will not

Every collection here is Hilbert-ordered and carries a `bbox` struct with
GeoParquet 1.1 covering metadata. Hilbert ordering makes each row group
spatially coherent, and the bbox statistics then let a reader skip most of a
file without decoding it.

**DuckDB does not apply this automatically**, even though the metadata is
correct and it can see it. Writing the predicate yourself is worth 3 to 7 times
on a spatial query, measured on these files:

| Query against 1.8M buildings | Time |
|---|---|
| `ST_Within` alone | 0.27 s |
| `bbox` predicate, then `ST_Within` | 0.04 s |

The pattern is to filter on the cheap rectangle first and let the exact
predicate run only on what survives:

```sql
INSTALL spatial; LOAD spatial;

SELECT count(*)
FROM read_parquet('cadastru_data_cladiri/cadastru_data_cladiri.parquet')
WHERE bbox.xmin >= 200000 AND bbox.xmax <= 210000
  AND bbox.ymin >= 180000 AND bbox.ymax <= 190000
  AND ST_Within(geometry, ST_MakeEnvelope(200000, 180000, 210000, 190000));
```

Coordinates are metres, so that is a 10 km window. For a join, derive the
bounds of the join target once and prefilter against them; the worked example
is in the join section below.

This matters most on exactly the collections where it is easiest to forget:
5.2M parcels, 3.3M roof polygons, 2.0M fences. A naive `ST_Within` against the
flood extents takes close to an hour on 1.8M buildings and a few minutes with
the prefilter.

## Join keys

`UAT2` is the join target for anything you want aggregated by raion or
municipality. It holds 35 rows, one per second-level administrative unit, and
is small enough to broadcast.

Spatial joins are the reliable path. The cadastral layers carry `gid` and
`objectid` values that are unique within a layer, and nothing in the source
documents them as foreign keys across layers, so do not treat them as such.

```sql
-- Buildings per raion, prefiltered on each raion's bounds
INSTALL spatial; LOAD spatial;

WITH units AS (
  SELECT name, geometry,
         ST_XMin(geometry) x0, ST_YMin(geometry) y0,
         ST_XMax(geometry) x1, ST_YMax(geometry) y1
  FROM read_parquet('cadastru_data_uat2/cadastru_data_uat2.parquet')
)
SELECT u.name, count(*) AS buildings
FROM read_parquet('cadastru_data_cladiri/cadastru_data_cladiri.parquet') b
JOIN units u
  ON b.bbox.xmin BETWEEN u.x0 AND u.x1
 AND b.bbox.ymin BETWEEN u.y0 AND u.y1
 AND ST_Within(ST_Centroid(b.geometry), u.geometry)
GROUP BY u.name
ORDER BY buildings DESC;
```

Both sides are EPSG:4026, so this needs no transform. That is the reason the
source CRS is preserved.

## The base map is one collection with a layer_name column

`maps_base_map_2017` merges 90 source layers that differed only by feature
class. Filter on `layer_name` for the feature class you want, and on
`source_layer` for the exact WFS layer a row came from.

```sql
-- What feature classes exist, and how many rows each
SELECT layer_name, count(*) AS n
FROM read_parquet('maps_base_map_2017/base_map_2017_line.parquet')
GROUP BY layer_name
ORDER BY n DESC;
```

Three assets, one per geometry type: `_point`, `_line`, `_area`. Query the one
matching the geometry you need, or read all three with a glob when you do not
care.

## Quirks that produce silently wrong answers

- **The catalog is curated, not complete.** `docs/layer-inventory.json` lists
  every source layer with its status. Do not infer that a layer is absent from
  the portal because it is absent here.
- **Coded columns are undecoded.** The service publishes no code lists, so
  `layer_code`, `layer`, and `medium` carry values whose meaning the source
  never states. Where a style reveals values, this catalog reports the values
  and not their meaning. `fond_construit.perioada` takes `ante 44`, `44-91`,
  `post 91`, and `incert`, verified against the data, with the source defining
  none of them.
- **Titles preserve source errors.** `Bulildings_polygon`, `building brige`,
  and `Combatere daunatorilio` are the source's spellings. Only the `title:ro`,
  `title:ru`, and `title:en` alternates are spelled correctly.
- **Canonical language varies by collection.** The `maps` workspace publishes
  English titles and every other workspace publishes Romanian, so `title` is
  not uniformly one language. Use `title:en`, `title:ro`, or `title:ru` when
  you need a known language.
- **Empty geometries exist.** `lm17_point_antenna_mast` carried 72 null
  geometries out of 1,551. Filter on `geometry IS NOT NULL` before a spatial
  predicate.
- **The upstream server is not deterministic.** Its layer list and one title
  vary between identical requests. The counts in this catalog were verified
  against the server at extraction time and are recorded in each collection.

## Structure

Assets and structural links resolve relative to the object that carries them.
Catalogs here carry no `self` link, so a client tracks its own location.

Metadata lives in a git repository at
[github.com/nlebovits/moldova-geodata](https://github.com/nlebovits/moldova-geodata),
linked from the root catalog as `rel: vcs`. Corrections are welcome as pull
requests, including to the Romanian, Russian, and English term table in
`docs/terms.json`.
