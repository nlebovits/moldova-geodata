# AGENTS.md — Corine Land Cover 2018

Moldova's CORINE land cover for 2018: **15,962 polygons** classified to the
standard three-level CLC nomenclature.

This is the most immediately usable collection in the catalog, for one reason
worth stating up front: **its codes are decoded.** Almost everywhere else on
this server a coded column arrives with no code list, and the catalog carries
the codes undescribed rather than guessing. Here the source ships `level_1`,
`level_2`, and `level_3` as English text beside the numeric `code`, so the
data explains itself.

## Ce este / Что это / What this is

**RO.** Corine Land Cover 2018. Conține 15 962 poligoane extrase din spațiul
de lucru `corine` al serverului geodata.gov.md prin WFS 2.0.0 la data de
2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99 / Moldova
TM (EPSG:4026). Fiind proiectate în metri, `ST_Area` întoarce metri pătrați,
iar un predicat spațial scris pentru un dreptunghi WGS84 nu va găsi nimic și
nu va semnala nicio eroare. Secțiunile de mai jos — interogări, schemă, note —
sunt în engleză.

**RU.** Corine Land Cover 2018. Содержит 15 962 полигонов, извлечённых из
рабочего пространства `corine` сервера geodata.gov.md через WFS 2.0.0 от
2026-08-16. Координаты сохранены в исходной системе MOLDREF99 / Moldova TM
(EPSG:4026). Поскольку координаты проекционные и заданы в метрах, `ST_Area`
возвращает квадратные метры, а пространственный предикат, записанный для
прямоугольника в WGS84, не найдёт ничего и не выдаст ошибки. Разделы ниже —
запросы, схема, примечания — на английском языке.

**EN.** Corine Land Cover 2018. Holds 15 962 polygons extracted from the
`corine` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16. Coordinates
are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026). Being
projected in metres, `ST_Area` returns square metres, and a spatial predicate
written against a WGS84 envelope will match nothing without raising an error.
The sections below — queries, schema, notes — are in English.

## Overview

Extracted from `corine:clc_2018_aggregate` over WFS 2.0.0 on 2026-08-16,
matching the server's own count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**: projected, metric,
unreprojected. `ST_Area` returns square metres directly.

## Accessing the data

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT code, level_3, ST_Area(geometry) / 1e6 AS km2
FROM read_parquet(
  'https://data.source.coop/nlebovits/moldova-geodata/'
  || 'corine_clc_2018_aggregate/corine_clc_2018_aggregate.parquet')
LIMIT 10;
```

## Schema & field notes

| Column | Type | Notes |
|---|---|---|
| `id` | VARCHAR | Unique across all 15,962 rows |
| `code` | BIGINT | CLC code, 23 distinct values present. Three digits, where each digit is a level of the hierarchy |
| `level_1` | VARCHAR | Five classes: agricultural, forest and semi-natural, artificial, water bodies, wetlands |
| `level_2` | VARCHAR | 13 classes |
| `level_3` | VARCHAR | 23 classes, matching `code` one to one |
| `geometry` | GEOMETRY(EPSG:4026) | Polygons in metres |
| `bbox` | STRUCT | Bounding box for spatial pruning |

### Level 1, measured

| Class | Polygons |
|---|---|
| AGRICULTURAL AREAS | 9,728 |
| FOREST AND SEMI-NATURAL AREAS | 3,956 |
| ARTIFICIAL SURFACES | 1,720 |
| WATER BODIES | 312 |
| WETLANDS | 246 |

The most common level 3 classes are transitional woodland-scrub (2,854),
pastures (2,704), fruit trees and berry plantations (1,890), non-irrigated
arable land (1,836), and complex cultivation patterns (1,623).

## Data quality & usage notes

- **Only 23 of the CLC nomenclature's 44 classes occur in Moldova.** The
  catalog's default style was trimmed to match: it shipped with 45 legend
  entries over 23 present values, so half the legend described land cover the
  map could never show.
- **`code` and `level_3` are redundant.** Group on either; they agree exactly.
- Polygon counts are not areas. A single large agricultural polygon and a
  small urban one count the same, so weight by `ST_Area(geometry)` for
  anything about land coverage.

## Example queries

Land cover by area, which is usually the question:

```sql
INSTALL spatial; LOAD spatial;

SELECT level_1,
       round(sum(ST_Area(geometry)) / 1e6, 1) AS km2,
       count(*) AS polygons
FROM read_parquet('corine_clc_2018_aggregate/corine_clc_2018_aggregate.parquet')
GROUP BY level_1
ORDER BY km2 DESC;
```

Detailed classes within agriculture:

```sql
INSTALL spatial; LOAD spatial;

SELECT level_3, round(sum(ST_Area(geometry)) / 1e6, 1) AS km2
FROM read_parquet('corine_clc_2018_aggregate/corine_clc_2018_aggregate.parquet')
WHERE level_1 = 'AGRICULTURAL AREAS'
GROUP BY level_3
ORDER BY km2 DESC;
```

## Related collections

`corine_clc_2000_aggregate` and `corine_clc_2023_aggregate` carry the same
schema for their years, and `corine_change_2018_2023_aggregate` and
`corine_change_2018_2000_aggregate` hold the change polygons directly, which
is cheaper and safer than differencing two years yourself.

For land cover by raion, join to `cadastru_data_uat2`. Both are EPSG:4026, so
no transform is needed:

```sql
INSTALL spatial; LOAD spatial;

SELECT u.name, c.level_1,
       round(sum(ST_Area(ST_Intersection(c.geometry, u.geometry))) / 1e6, 1) AS km2
FROM read_parquet('corine_clc_2018_aggregate/corine_clc_2018_aggregate.parquet') c
JOIN read_parquet('cadastru_data_uat2/cadastru_data_uat2.parquet') u
  ON ST_Intersects(c.geometry, u.geometry)
GROUP BY u.name, c.level_1
ORDER BY u.name, km2 DESC;
```

`ST_Intersection` rather than centroid containment here, because land cover
polygons are large and routinely straddle a raion boundary. Clipping gives the
area actually inside each raion instead of assigning the whole polygon to one.

The catalog's [AGENTS.md](../AGENTS.md) covers what applies everywhere.
