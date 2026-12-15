# AGENTS.md — Base map 2017

## Despre date / О данных / About the data

**RO.** Harta topografică națională de bază 2017 conține 12,127,863 entități
reunite din 87 straturi WFS. Filtrați după `layer_name`. Coordonatele rămân în
MOLDREF99 / Moldova TM (EPSG:4026).

**RU.** Национальная топографическая базовая карта 2017 года содержит
12,127,863 объектов, объединённых из 87 слоёв WFS. Фильтруйте по `layer_name`.
Координаты сохранены в MOLDREF99 / Moldova TM (EPSG:4026).

**EN.** The 2017 national topographic base map contains 12,127,863 features
merged from 87 WFS layers. Filter by `layer_name`. Coordinates remain in
MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

Extracted from the `maps` workspace over WFS 2.0.0 on 2026-08-16. Coordinates
are **MOLDREF99 / Moldova TM (EPSG:4026)**, projected and metric.

Three assets, one per geometry type, because a single file cannot hold mixed
geometry cleanly:

| Asset | Features | Feature classes |
|---|---|---|
| `line/` (8 partition files) | 5,954,984 | 69 |
| `base_map_2017_area.parquet` | 3,327,484 | 7 |
| `base_map_2017_point.parquet` | 2,845,395 | 19 real, plus noise (see below) |

The line asset is partitioned; the others are single files.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
-- A glob needs a bucket listing, which plain HTTPS cannot give. The bucket
-- reads anonymously. Its name has dots, so use path-style addressing.
CREATE OR REPLACE SECRET moldova (TYPE s3, KEY_ID '', SECRET '',
  REGION 'us-west-2', URL_STYLE 'path');

-- What feature classes exist, and how many of each
SELECT layer_name, count(*) AS n
FROM read_parquet(
  's3://us-west-2.opendata.source.coop/nlebovits/moldova-geodata/maps/base_map_2017/line/*/*.parquet')
GROUP BY layer_name
ORDER BY n DESC;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `layer_name` | VARCHAR | Feature class: `fence`, `roof_area`, `contour_line`. The column to filter on, with one caveat below |
| `source_layer` | VARCHAR | The WFS layer each row came from, so the merge is reversible. **Always reliable**, unlike `layer_name` |
| `gid` | BIGINT | Source row id, unique within its originating layer and not across layers |
| `layer` | BIGINT | CAD layer code. The source publishes no code list |
| `z` | DOUBLE | Elevation in metres from the source survey, populated throughout |
| `medium` | VARCHAR | Source-coded flag, no published code list |
| `shape_leng` | DOUBLE | Length in metres, present on line rows only |
| `geometry` | GEOMETRY(EPSG:4026) | Projected metres |
| `bbox` | STRUCT | Bounding box for spatial pruning |

### `layer_name` is corrupt on part of one source layer

**32,325 rows carry an elevation number in `layer_name` instead of a feature
class**, producing values like `202`, `198`, and `-1`. Every one comes from
`maps_lm17_point_spot_height_peak`, and they inflate the point asset's apparent
class count from 19 to 227. Counting by `source_layer` gives 925,860 spot
heights; counting by `layer_name` gives 893,535.

This is a defect in the source, not in the merge, and it is left in place
rather than repaired, because deciding what those rows *should* say would mean
inventing it.

Filter on `source_layer` when you need certainty:

```sql
-- Correct: spot heights by their source layer
SELECT count(*), round(min(z)), round(max(z))
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/maps/base_map_2017/base_map_2017_point.parquet')
WHERE source_layer = 'maps_lm17_point_spot_height_peak';

-- Misleading: misses the 32,325 rows whose layer_name is a number
SELECT count(*)
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/maps/base_map_2017/base_map_2017_point.parquet')
WHERE layer_name = 'spot_height_peak';
```

## Data quality

- **Some `z` values are impossible.** Spot heights run from -2 m to 9,610 m,
  and Moldova's highest point is 430 m. The roof polygons, by contrast, top out
  at 431 m, which is credible. Filter `z` before using it for anything
  quantitative; the source offers no flag distinguishing good values from bad.
- **This is the only elevation data in the catalog.** WCS is disabled on the
  source server, so the digital terrain model and hillshades cannot be
  mirrored. `z` here, together with `contour_line` and `spot_height_peak`, is
  what remains.
- **Roof outlines are absent by choice.** `lm17_line_roof_outline` was the
  boundary of `roof_area`, measured at a length-to-perimeter ratio of 1.000
  across 3.29M features. Recover it with `ST_Boundary(geometry)` on the area
  asset.
- **Two layers were excluded for schema, not content.** `lm17_area_delivery10`
  and `lm17_line_noise_deflection_wall` carry different columns and no
  `layer_name`, so they publish as their own collections.
- `layer` and `medium` are codes the source never defines. They are carried
  verbatim.

## Spatial filtering

Every asset here is Hilbert-ordered with GeoParquet 1.1 covering metadata, and
DuckDB will not use it unless you write the predicate. On this catalog that is
worth between 3x and 15x:

```sql
INSTALL httpfs; LOAD httpfs;
INSTALL spatial; LOAD spatial;
-- A glob needs a bucket listing, which plain HTTPS cannot give. The bucket
-- reads anonymously. Its name has dots, so use path-style addressing.
CREATE OR REPLACE SECRET moldova (TYPE s3, KEY_ID '', SECRET '',
  REGION 'us-west-2', URL_STYLE 'path');

SELECT layer_name, count(*)
FROM read_parquet('s3://us-west-2.opendata.source.coop/nlebovits/moldova-geodata/maps/base_map_2017/line/*/*.parquet')
WHERE bbox.xmin >= 200000 AND bbox.xmax <= 210000
  AND bbox.ymin >= 180000 AND bbox.ymax <= 190000
GROUP BY layer_name
ORDER BY 2 DESC;
```

## Example queries

Building roofs with their heights, which is what most people want here:

```sql
INSTALL spatial; LOAD spatial;

SELECT count(*) AS roofs,
       round(min(z)) AS lowest_m,
       round(max(z)) AS highest_m,
       round(sum(ST_Area(geometry)) / 1e6, 1) AS km2
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/maps/base_map_2017/base_map_2017_area.parquet')
WHERE layer_name = 'roof_area';
```

Contours for a window, prefiltered:

```sql
INSTALL spatial; LOAD spatial;
INSTALL httpfs; LOAD httpfs;
-- A glob needs a bucket listing, which plain HTTPS cannot give. The bucket
-- reads anonymously. Its name has dots, so use path-style addressing.
CREATE OR REPLACE SECRET moldova (TYPE s3, KEY_ID '', SECRET '',
  REGION 'us-west-2', URL_STYLE 'path');
SELECT z, ST_Length(geometry) AS length_m
FROM read_parquet('s3://us-west-2.opendata.source.coop/nlebovits/moldova-geodata/maps/base_map_2017/line/*/*.parquet')
WHERE layer_name = 'contour_line'
  AND bbox.xmin >= 200000 AND bbox.xmax <= 210000
  AND bbox.ymin >= 180000 AND bbox.ymax <= 190000;
```

## Related collections

`cadastru/cladiri` holds 1,838,203 cadastral building footprints, which
are a different survey from these roof polygons and will not agree row for row.
The cadastre records legal extent; the base map records what the survey saw.

`cadastru/uat2` is the join target for raion-level aggregation. The
catalog's [AGENTS.md](../../AGENTS.md) covers the joins and the CRS.
