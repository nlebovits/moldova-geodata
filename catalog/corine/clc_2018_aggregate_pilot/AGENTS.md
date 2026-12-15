# AGENTS.md — Corine Land Cover 2018 Pilot

## Despre date / О данных / About the data

**RO.** Corine Land Cover 2018, proiect-pilot. Conține 1 845 poligoane extrase
din spațiul de lucru `corine` al serverului geodata.gov.md prin WFS 2.0.0 la
data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99 /
Moldova TM (EPSG:4026).

**RU.** Corine Land Cover 2018, пилотный проект. Содержит 1 845 полигонов,
извлечённых из рабочего пространства `corine` сервера geodata.gov.md через WFS
2.0.0 от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 /
Moldova TM (EPSG:4026).

**EN.** Corine Land Cover 2018 Pilot. Holds 1 845 polygons extracted from the
`corine` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16. Coordinates
are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`1,845` features extracted from `corine:clc_2018_aggregate_pilot` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/corine/clc_2018_aggregate_pilot/corine_clc_2018_aggregate_pilot.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `id` | BIGINT | 1,845 distinct values; range 1 to 1,845 |
| `code` | BIGINT | 18 distinct values. **The source publishes no code list**, so the meaning is unknown |
| `level_1` | VARCHAR | 5 distinct values; most frequent `AGRICULTURAL AREAS`, `FOREST AND SEMI-NATURAL AREAS`, `ARTIFICIAL SURFACES` |
| `level_2` | VARCHAR | 13 distinct values; most frequent `Permanent crops`, `Heterogeneous agricultural areas`, `Scrub and/or herbaceous associations` |
| `level_3` | VARCHAR | 18 distinct values; most frequent `Fruit trees and berry plantations`, `Non-irrigated arable land`, `Vineyards` |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`code`, 18 distinct values, most common first:

| Value | Rows |
|---|---|
| `222` | 298 |
| `211` | 226 |
| `221` | 224 |
| `324` | 221 |
| `231` | 207 |
| `112` | 185 |
| `242` | 157 |
| `243` | 111 |

`level_1`, 5 distinct values, most common first:

| Value | Rows |
|---|---|
| `AGRICULTURAL AREAS` | 1,223 |
| `FOREST AND SEMI-NATURAL AREAS` | 338 |
| `ARTIFICIAL SURFACES` | 240 |
| `WATER BODIES` | 36 |
| `WETLANDS` | 8 |

`level_2`, 13 distinct values, most common first:

| Value | Rows |
|---|---|
| `Permanent crops` | 522 |
| `Heterogeneous agricultural areas` | 268 |
| `Scrub and/or herbaceous associations` | 230 |
| `Arable land` | 226 |
| `Pastures` | 207 |
| `Urban fabric` | 185 |
| `Forests` | 102 |
| `Industrial, commercial and transport units` | 36 |

`level_3`, 18 distinct values, most common first:

| Value | Rows |
|---|---|
| `Fruit trees and berry plantations` | 298 |
| `Non-irrigated arable land` | 226 |
| `Vineyards` | 224 |
| `Transitional woodland-scrub` | 221 |
| `Pastures` | 207 |
| `Discontinuous urban fabric` | 185 |
| `Complex cultivation patterns` | 157 |
| `Land principally occupied by agriculture, with significant areas of natural vegetation` | 111 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 1,841 `MULTIPOLYGON`, 4 `POLYGON`.
- Extent (EPSG:4026): x 188,343 to 245,513 m, y 205,560 to 262,669 m (57.2 × 57.1 km).
- Polygon area: median 0.66 km², range 21,500 m² to 181.09 km².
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
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/corine/clc_2018_aggregate_pilot/corine_clc_2018_aggregate_pilot.parquet');
```

Distribution of `code`:

```sql
SELECT "code", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/corine/clc_2018_aggregate_pilot/corine_clc_2018_aggregate_pilot.parquet')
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
