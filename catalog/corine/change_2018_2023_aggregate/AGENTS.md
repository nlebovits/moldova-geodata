# AGENTS.md — Land Cover Change 2018-2023

## Despre date / О данных / About the data

**RO.** Schimbarea acoperirii terenurilor 2018-2023. Conține 1 308 poligoane
extrase din spațiul de lucru `corine` al serverului geodata.gov.md prin WFS
2.0.0 la data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă
MOLDREF99 / Moldova TM (EPSG:4026).

**RU.** Изменение земельного покрова 2018-2023. Содержит 1 308 полигонов,
извлечённых из рабочего пространства `corine` сервера geodata.gov.md через WFS
2.0.0 от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 /
Moldova TM (EPSG:4026).

**EN.** Land Cover Change 2018-2023. Holds 1 308 polygons extracted from the
`corine` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16. Coordinates
are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`1,308` features extracted from `corine:change_2018_2023_aggregate` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/corine/change_2018_2023_aggregate/corine_change_2018_2023_aggregate.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `id` | BIGINT | 1,308 distinct values; range 1 to 1,308 |
| `code` | BIGINT | 11 distinct values. **The source publishes no code list**, so the meaning is unknown |
| `level_1` | VARCHAR | 5 distinct values; most frequent `AGRICULTURAL AREAS`, `FOREST AND SEMI-NATURAL AREAS`, `WATER BODIES` |
| `level_2` | VARCHAR | 9 distinct values; most frequent `Permanent crops`, `Arable land`, `Scrub and/or herbaceous associations` |
| `level_3` | VARCHAR | 11 distinct values; most frequent `Fruit trees and berry plantations`, `Non-irrigated arable land`, `Vineyards` |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`code`, 11 distinct values, most common first:

| Value | Rows |
|---|---|
| `222` | 479 |
| `211` | 288 |
| `221` | 192 |
| `324` | 167 |
| `231` | 156 |
| `242` | 9 |
| `512` | 7 |
| `411` | 4 |

`level_1`, 5 distinct values, most common first:

| Value | Rows |
|---|---|
| `AGRICULTURAL AREAS` | 1,125 |
| `FOREST AND SEMI-NATURAL AREAS` | 171 |
| `WATER BODIES` | 7 |
| `WETLANDS` | 4 |
| `ARTIFICIAL SURFACES` | 1 |

`level_2`, 9 distinct values, most common first:

| Value | Rows |
|---|---|
| `Permanent crops` | 671 |
| `Arable land` | 288 |
| `Scrub and/or herbaceous associations` | 167 |
| `Pastures` | 156 |
| `Heterogeneous agricultural areas` | 10 |
| `Inland waters` | 7 |
| `Forests` | 4 |
| `Inland wetlands` | 4 |

`level_3`, 11 distinct values, most common first:

| Value | Rows |
|---|---|
| `Fruit trees and berry plantations` | 479 |
| `Non-irrigated arable land` | 288 |
| `Vineyards` | 192 |
| `Transitional woodland-scrub` | 167 |
| `Pastures` | 156 |
| `Complex cultivation patterns` | 9 |
| `Water bodies` | 7 |
| `Broad-leaved forest` | 4 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 1,308 `MULTIPOLYGON`.
- Extent (EPSG:4026): x 85,399 to 329,843 m, y 43,955 to 369,909 m (244.4 × 326.0 km).
- Polygon area: median 0.17 km², range 11,089 m² to 4.35 km².
<!-- geometry:end -->

<!-- styles:start -->
## Styles

`styles/default.json` is the default style, converted from the publisher's
GeoServer SLD where one exists.

- `styles/level-1.json` colours by `level_1`, one colour per value.
<!-- styles:end -->

## Data quality

- Every row has a geometry: the Parquet footer statistics record no nulls
  in `geometry`.
- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- `code` carry codes the source never defines. They are preserved verbatim
  without interpretation.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/corine/change_2018_2023_aggregate/corine_change_2018_2023_aggregate.parquet');
```

Distribution of `code`:

```sql
SELECT "code", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/corine/change_2018_2023_aggregate/corine_change_2018_2023_aggregate.parquet')
GROUP BY 1 ORDER BY n DESC;
```

## Spatial filtering

The file is Hilbert-ordered and has a `bbox` covering column. Filter on `bbox`
before the exact predicate. The query and its measured speed-up are in the
catalog guide's [Spatial filtering](../../AGENTS.md#spatial-filtering) section.

## Related collections

The other collections in `corine` are listed in the [subcatalog guide](../AGENTS.md).
To aggregate by raion or municipality, join to `cadastru/uat2`, which is also
EPSG:4026. The bbox-prefiltered join is in the catalog guide's
[Joins](../../AGENTS.md#joins) section.
