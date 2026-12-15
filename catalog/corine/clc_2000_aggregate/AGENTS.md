# AGENTS.md — Corine Clc 2000 Aggregate

## Despre date / О данных / About the data

**RO.** Corine Land Cover 2000. Conține 15 581 poligoane extrase din spațiul
de lucru `corine` al serverului geodata.gov.md prin WFS 2.0.0 la data de
2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99 / Moldova
TM (EPSG:4026).

**RU.** Corine Land Cover 2000. Содержит 15 581 полигонов, извлечённых из
рабочего пространства `corine` сервера geodata.gov.md через WFS 2.0.0 от
2026-08-16. Координаты сохранены в исходной системе MOLDREF99 / Moldova TM
(EPSG:4026).

**EN.** Corine Land Cover 2000. Holds 15 581 polygons extracted from the
`corine` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16. Coordinates
are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`15,581` features extracted from `corine:clc_2000_aggregate` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/corine/clc_2000_aggregate/corine_clc_2000_aggregate.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `id` | BIGINT | 15,581 distinct values; range 1 to 15,581 |
| `code` | BIGINT | 23 distinct values. **The source publishes no code list**, so the meaning is unknown |
| `level_1` | VARCHAR | 5 distinct values; most frequent `AGRICULTURAL AREAS`, `FOREST AND SEMI-NATURAL AREAS`, `ARTIFICIAL SURFACES` |
| `level_2` | VARCHAR | 13 distinct values; most frequent `Permanent crops`, `Pastures`, `Scrub and/or herbaceous associations` |
| `level_3` | VARCHAR | 23 distinct values; most frequent `Pastures`, `Transitional woodland-scrub`, `Non-irrigated arable land` |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`code`, 23 distinct values, most common first:

| Value | Rows |
|---|---|
| `231` | 2,676 |
| `324` | 2,636 |
| `211` | 1,853 |
| `222` | 1,712 |
| `242` | 1,475 |
| `112` | 1,272 |
| `221` | 1,239 |
| `311` | 933 |

`level_1`, 5 distinct values, most common first:

| Value | Rows |
|---|---|
| `AGRICULTURAL AREAS` | 9,620 |
| `FOREST AND SEMI-NATURAL AREAS` | 3,715 |
| `ARTIFICIAL SURFACES` | 1,715 |
| `WATER BODIES` | 296 |
| `WETLANDS` | 235 |

`level_2`, 13 distinct values, most common first:

| Value | Rows |
|---|---|
| `Permanent crops` | 2,951 |
| `Pastures` | 2,676 |
| `Scrub and/or herbaceous associations` | 2,636 |
| `Heterogeneous agricultural areas` | 2,140 |
| `Arable land` | 1,853 |
| `Urban fabric` | 1,272 |
| `Forests` | 1,078 |
| `Industrial, commercial and transport units` | 368 |

`level_3`, 23 distinct values, most common first:

| Value | Rows |
|---|---|
| `Pastures` | 2,676 |
| `Transitional woodland-scrub` | 2,636 |
| `Non-irrigated arable land` | 1,853 |
| `Fruit trees and berry plantations` | 1,712 |
| `Complex cultivation patterns` | 1,475 |
| `Discontinuous urban fabric` | 1,272 |
| `Vineyards` | 1,239 |
| `Broad-leaved forest` | 933 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 15,581 `MULTIPOLYGON`.
- Extent (EPSG:4026): x 67,509 to 335,575 m, y 36,354 to 373,225 m (268.1 × 336.9 km).
- Polygon area: median 0.60 km², range 0.25 km² to 1,280.20 km².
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
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/corine/clc_2000_aggregate/corine_clc_2000_aggregate.parquet');
```

Distribution of `code`:

```sql
SELECT "code", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/corine/clc_2000_aggregate/corine_clc_2000_aggregate.parquet')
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
