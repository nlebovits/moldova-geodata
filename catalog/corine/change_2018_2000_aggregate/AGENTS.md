# AGENTS.md — Corine Change 2018 2000 Aggregate

## Despre date / О данных / About the data

**RO.** Schimbarea acoperirii terenurilor 2000-2018. Conține 4 867 poligoane
extrase din spațiul de lucru `corine` al serverului geodata.gov.md prin WFS
2.0.0 la data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă
MOLDREF99 / Moldova TM (EPSG:4026).

**RU.** Изменение земельного покрова 2000-2018. Содержит 4 867 полигонов,
извлечённых из рабочего пространства `corine` сервера geodata.gov.md через WFS
2.0.0 от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 /
Moldova TM (EPSG:4026).

**EN.** Land cover change 2000-2018. Holds 4 867 polygons extracted from the
`corine` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16. Coordinates
are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`4,867` features extracted from `corine:change_2018_2000_aggregate` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/corine/change_2018_2000_aggregate/corine_change_2018_2000_aggregate.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `id` | BIGINT | 4,867 distinct values; range 1 to 4,867 |
| `code` | BIGINT | 15 distinct values. **The source publishes no code list**, so the meaning is unknown |
| `level_1` | VARCHAR | 5 distinct values; most frequent `AGRICULTURAL AREAS`, `FOREST AND SEMI-NATURAL AREAS`, `WATER BODIES` |
| `level_2` | VARCHAR | 11 distinct values; most frequent `Arable land`, `Permanent crops`, `Scrub and/or herbaceous associations` |
| `level_3` | VARCHAR | 15 distinct values; most frequent `Non-irrigated arable land`, `Fruit trees and berry plantations`, `Transitional woodland-scrub` |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`code`, 15 distinct values, most common first:

| Value | Rows |
|---|---|
| `211` | 1,629 |
| `222` | 1,113 |
| `324` | 753 |
| `221` | 419 |
| `242` | 351 |
| `231` | 252 |
| `311` | 141 |
| `243` | 68 |

`level_1`, 5 distinct values, most common first:

| Value | Rows |
|---|---|
| `AGRICULTURAL AREAS` | 3,832 |
| `FOREST AND SEMI-NATURAL AREAS` | 906 |
| `WATER BODIES` | 51 |
| `WETLANDS` | 43 |
| `ARTIFICIAL SURFACES` | 35 |

`level_2`, 11 distinct values, most common first:

| Value | Rows |
|---|---|
| `Arable land` | 1,629 |
| `Permanent crops` | 1,532 |
| `Scrub and/or herbaceous associations` | 753 |
| `Heterogeneous agricultural areas` | 419 |
| `Pastures` | 252 |
| `Forests` | 153 |
| `Inland waters` | 51 |
| `Inland wetlands` | 43 |

`level_3`, 15 distinct values, most common first:

| Value | Rows |
|---|---|
| `Non-irrigated arable land` | 1,629 |
| `Fruit trees and berry plantations` | 1,113 |
| `Transitional woodland-scrub` | 753 |
| `Vineyards` | 419 |
| `Complex cultivation patterns` | 351 |
| `Pastures` | 252 |
| `Broad-leaved forest` | 141 |
| `Land principally occupied by agriculture, with significant areas of natural vegetation` | 68 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 4,854 `MULTIPOLYGON`, 13 `POLYGON`.
- Extent (EPSG:4026): x 69,431 to 325,229 m, y 38,951 to 367,856 m (255.8 × 328.9 km).
- Polygon area: median 0.25 km², range 4,200 m² to 16.61 km².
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
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/corine/change_2018_2000_aggregate/corine_change_2018_2000_aggregate.parquet');
```

Distribution of `code`:

```sql
SELECT "code", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/corine/change_2018_2000_aggregate/corine_change_2018_2000_aggregate.parquet')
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
