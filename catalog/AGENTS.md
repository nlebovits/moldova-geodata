# Agent guide for the Moldova geodata catalog

## Despre catalog / О каталоге / About the catalog

**RO.** Catalogul conține date geospațiale selectate din geodata.gov.md.
Româna este limba de referință. Textele în rusă și engleză sunt traduceri.

**RU.** Каталог содержит избранные геопространственные данные geodata.gov.md.
Румынский текст является основным; русский и английский тексты — переводы.

**EN.** This catalog contains selected geospatial data from geodata.gov.md.
Romanian is authoritative; Russian and English are translations.

## Data access

Downloadable collections contain GeoParquet in MOLDREF99 / Moldova TM
(EPSG:4026). This CRS is projected and uses metres. PMTiles are Web Mercator.

```sql
INSTALL spatial; LOAD spatial;
INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet(
  'https://data.source.coop/nlebovits/moldova-geodata/'
  || 'cadastru/uat2/cadastru_data_uat2.parquet'
)
LIMIT 10;
```

DuckDB may interpret `EPSG:4326` in latitude-longitude order. Use `OGC:CRS84`
for longitude-latitude order, or set `geometry_always_xy = true`.

```sql
INSTALL spatial; LOAD spatial;
INSTALL httpfs; LOAD httpfs;
SET geometry_always_xy = true;

SELECT ST_Transform(geometry, 'EPSG:4026', 'OGC:CRS84')
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/cadastru/uat2/cadastru_data_uat2.parquet');
```

## Spatial filtering

Files are Hilbert-ordered and include a `bbox` struct with GeoParquet 1.1
covering metadata. DuckDB does not add the bounding-box filter automatically.
Apply it before the exact spatial predicate:

```sql
INSTALL spatial; LOAD spatial;
SELECT count(*)
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/cadastru/cladiri/cadastru_data_cladiri.parquet')
WHERE bbox.xmin >= 200000 AND bbox.xmax <= 210000
  AND bbox.ymin >= 180000 AND bbox.ymax <= 190000
  AND ST_Within(
        geometry,
        ST_MakeEnvelope(200000, 180000, 210000, 190000)
      );
```

The coordinates are metres; this example uses a 10 km square. Measured catalog
queries were 3–7 times faster with the explicit `bbox` filter. Performance
varies by collection and query.

## Joins

Use `cadastru/uat2` for aggregation by second-level administrative unit.
It contains 35 units and uses the same CRS as the other downloadable
collections.

Prefer spatial joins. Fields such as `gid` and `objectid` are identifiers within
a source layer. The source does not document them as foreign keys between
layers.

```sql
INSTALL spatial; LOAD spatial;
WITH units AS (
  SELECT name, geometry,
         ST_XMin(geometry) AS x0, ST_YMin(geometry) AS y0,
         ST_XMax(geometry) AS x1, ST_YMax(geometry) AS y1
  FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/cadastru/uat2/cadastru_data_uat2.parquet')
)
SELECT u.name, count(*) AS buildings
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/cadastru/cladiri/cadastru_data_cladiri.parquet') AS b
JOIN units AS u
  ON b.bbox.xmin BETWEEN u.x0 AND u.x1
 AND b.bbox.ymin BETWEEN u.y0 AND u.y1
 AND ST_Within(ST_Centroid(b.geometry), u.geometry)
GROUP BY u.name
ORDER BY buildings DESC;
```

## Base map

`maps/base_map_2017` combines source layers that share a schema. Use
`layer_name` for the feature class and `source_layer` for the exact WFS layer.
It has separate point, line, and area assets.

```sql
INSTALL httpfs; LOAD httpfs;
-- A glob needs a bucket listing, which plain HTTPS cannot give. The bucket
-- reads anonymously. Its name has dots, so use path-style addressing.
CREATE OR REPLACE SECRET moldova (TYPE s3, KEY_ID '', SECRET '',
  REGION 'us-west-2', URL_STYLE 'path');
SELECT layer_name, count(*) AS features
FROM read_parquet('s3://us-west-2.opendata.source.coop/nlebovits/moldova-geodata/maps/base_map_2017/line/*/*.parquet')
GROUP BY layer_name
ORDER BY features DESC;
```

The source has incorrect `layer_name` values on part of the spot-height layer.
Use `source_layer` when exact source membership matters.

## Data limitations

- The catalog is curated. Absence from this catalog does not prove absence from
  the source portal.
- Coded columns are preserved without interpretation when the source provides
  no code list.
- Canonical source titles may contain spelling errors. Corrected translations
  are stored in the language-specific fields.
- Canonical language varies: `maps` uses English and the other workspaces use
  Romanian. Select a language-specific field when a fixed language is required.
- Some source rows have null geometry. Filter with `geometry IS NOT NULL` before
  spatial operations.
- The GeoServer backends return inconsistent layer metadata. Counts were checked
  during extraction and are recorded per collection.

## Catalog structure

Links and asset paths are relative to the JSON document that contains them.
The catalog currently has no `self` link. Clients must retain the location from
which each document was loaded.

Do not infer undocumented columns, code meanings, or join keys. Collection
`AGENTS.md` files contain only source statements and measurements from the data.
