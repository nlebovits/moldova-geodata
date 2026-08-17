# AGENTS.md — Base map 2017

Moldova's 2017 national topographic base map: **12,127,863 features** merged
from 88 WFS layers into one collection.

The source publishes this as 88 separate layers, one per feature class —
`fence`, `veranda`, `chimney_edge`, `roof_area` — which share a single schema
and differ only in what they contain. That is how GeoServer publishes a CAD
drawing, not how the data is modelled. Here it is one collection you filter,
which is the question a reader actually asks.

## Ce este / Что это / What this is

**RO.** Harta topografică națională de bază 2017, 12,127,863 entități unite
din 87 straturi WFS publicate separat pe clase de obiecte. Filtrați pe
`layer_name` pentru o clasă de obiecte. Coordonatele sunt păstrate în
MOLDREF99 / Moldova TM (EPSG:4026). Fiind proiectate în metri, `ST_Area`
întoarce metri pătrați, iar un predicat spațial scris pentru un dreptunghi
WGS84 nu va găsi nimic și nu va semnala nicio eroare. Secțiunile de mai jos —
interogări, schemă, note — sunt în engleză.

**RU.** Национальная топографическая базовая карта 2017 года, 12,127,863
объектов, объединённых из 87 слоёв WFS, публикуемых по классам объектов.
Фильтруйте по `layer_name`. Координаты сохранены в MOLDREF99 / Moldova TM
(EPSG:4026). Поскольку координаты проекционные и заданы в метрах, `ST_Area`
возвращает квадратные метры, а пространственный предикат, записанный для
прямоугольника в WGS84, не найдёт ничего и не выдаст ошибки. Разделы ниже —
запросы, схема, примечания — на английском языке.

**EN.** The 2017 national topographic base map 12,127,863 features merged from
87 WFS layers that the source publishes separately by feature class. Those
layers share one schema and differ only in what they contain, so they are
carried here as a single collection with a `layer_name` column rather than as
87 near-identical collections. Filter on `layer_name` for a feature class, or
on `source_layer` for the exact WFS layer a row came from. Three assets, one
per geometry type. Coordinates are kept in the source system, MOLDREF99 /
Moldova TM (EPSG:4026). Being projected in metres, `ST_Area` returns square
metres, and a spatial predicate written against a WGS84 envelope will match
nothing without raising an error. The sections below — queries, schema, notes
— are in English.

## Overview

Extracted from the `maps` workspace over WFS 2.0.0 on 2026-08-16. Coordinates
are **MOLDREF99 / Moldova TM (EPSG:4026)**, projected and metric.

Three assets, one per geometry type, because a single file cannot hold mixed
geometry cleanly:

| Asset | Features | Feature classes |
|---|---|---|
| `base_map_2017_line.parquet` | 5,954,984 | 69 |
| `base_map_2017_area.parquet` | 3,327,484 | 7 |
| `base_map_2017_point.parquet` | 2,845,395 | 19 real, plus noise (see below) |

The line asset is partitioned; the others are single files.

## Accessing the data

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

-- What feature classes exist, and how many of each
SELECT layer_name, count(*) AS n
FROM read_parquet(
  'https://data.source.coop/nlebovits/moldova-geodata/'
  || 'maps_base_map_2017/base_map_2017_line.parquet')
GROUP BY layer_name
ORDER BY n DESC;
```

## Schema & field notes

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
FROM read_parquet('maps_base_map_2017/base_map_2017_point.parquet')
WHERE source_layer = 'maps_lm17_point_spot_height_peak';

-- Misleading: misses the 32,325 rows whose layer_name is a number
SELECT count(*)
FROM read_parquet('maps_base_map_2017/base_map_2017_point.parquet')
WHERE layer_name = 'spot_height_peak';
```

## Data quality & usage notes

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

## Use the bbox column

Every asset here is Hilbert-ordered with GeoParquet 1.1 covering metadata, and
DuckDB will not use it unless you write the predicate. On this catalog that is
worth between 3x and 15x:

```sql
INSTALL spatial; LOAD spatial;

SELECT layer_name, count(*)
FROM read_parquet('maps_base_map_2017/base_map_2017_line.parquet')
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
FROM read_parquet('maps_base_map_2017/base_map_2017_area.parquet')
WHERE layer_name = 'roof_area';
```

Contours for a window, prefiltered:

```sql
SELECT z, ST_Length(geometry) AS length_m
FROM read_parquet('maps_base_map_2017/base_map_2017_line.parquet')
WHERE layer_name = 'contour_line'
  AND bbox.xmin >= 200000 AND bbox.xmax <= 210000
  AND bbox.ymin >= 180000 AND bbox.ymax <= 190000;
```

## Related collections

`cadastru_data_cladiri` holds 1,838,203 cadastral building footprints, which
are a different survey from these roof polygons and will not agree row for row.
The cadastre records legal extent; the base map records what the survey saw.

`cadastru_data_uat2` is the join target for raion-level aggregation. The
catalog's [AGENTS.md](../AGENTS.md) covers the joins and the CRS.
