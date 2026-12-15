# AGENTS.md — WaterPipe

## Despre date / О данных / About the data

**RO.** Conductă de apă. Conține 13 493 puncte extrase din spațiul de lucru
`utilities` al serverului geodata.gov.md prin WFS 2.0.0 la data de 2026-08-16.
Coordonatele sunt păstrate în sistemul sursă MOLDREF99 / Moldova TM
(EPSG:4026).

**RU.** Водопроводная труба. Содержит 13 493 точек, извлечённых из рабочего
пространства `utilities` сервера geodata.gov.md через WFS 2.0.0 от 2026-08-16.
Координаты сохранены в исходной системе MOLDREF99 / Moldova TM (EPSG:4026).

**EN.** Water pipe. Holds 13 493 points extracted from the `utilities`
workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16. Coordinates are kept
in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`13,493` features extracted from `utilities:WaterPipe` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/utilities/waterpipe/utilities_waterpipe.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `pipeDiameter` | BIGINT | 49 distinct values; range 0 to 4,000 |
| `pressure` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `waterType` | VARCHAR | A single value throughout: `potable` |
| `waterPipeType` | VARCHAR | 2 distinct values; most frequent `LL`, `ML` |
| `averageVolume` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `maxCapacity` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `pipeCoatingType` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `pipeMaterialType` | VARCHAR | 7 distinct values; most frequent `PE`, `steel`, `castIron` |
| `pipeShapeType` | VARCHAR | A single value throughout: `circle` |
| `utilityDeliveryType` | VARCHAR | 2 distinct values; most frequent `distribution`, `transport` |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`waterPipeType`, 2 distinct values, most common first:

| Value | Rows |
|---|---|
| `None` | 6,439 |
| `LL` | 5,535 |
| `ML` | 1,519 |

`pipeMaterialType`, 7 distinct values, most common first:

| Value | Rows |
|---|---|
| `None` | 7,320 |
| `PE` | 3,238 |
| `steel` | 1,721 |
| `castIron` | 1,108 |
| `PVC` | 52 |
| `asbestos` | 44 |
| `compositeConcrete` | 9 |
| `concrete` | 1 |

`utilityDeliveryType`, 2 distinct values, most common first:

| Value | Rows |
|---|---|
| `distribution` | 13,474 |
| `transport` | 19 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 13,492 `LINESTRING`, 1 `POINT`.
- Extent (EPSG:4026): x 104,689 to 239,545 m, y 81,801 to 339,218 m (134.9 × 257.4 km).
- Line length: median 23 m, range 0 m to 16.39 km.
<!-- geometry:end -->

<!-- styles:start -->
## Styles

`styles/default.json` is the default style, converted from the publisher's
GeoServer SLD where one exists.

- `styles/material.json` colours by `pipeMaterialType`, one colour per value.
- `styles/diameter.json` colours by `pipeDiameter`, five classes at the measured quintiles.
<!-- styles:end -->

## Data quality

- Every row has a geometry: the Parquet footer statistics record no nulls
  in `geometry`.
- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- `pressure`, `averageVolume`, `maxCapacity`, `pipeCoatingType` are empty in every row. The source publishes the columns and no
  values, so treat them as absent.
- `waterType`, `pipeShapeType` carry one value throughout, so they cannot discriminate.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/utilities/waterpipe/utilities_waterpipe.parquet');
```

Distribution of `waterPipeType`:

```sql
SELECT "waterPipeType", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/utilities/waterpipe/utilities_waterpipe.parquet')
GROUP BY 1 ORDER BY n DESC;
```

## Spatial filtering

The file is Hilbert-ordered and has a `bbox` covering column. Filter on `bbox`
before the exact predicate. The query and its measured speed-up are in the
catalog guide's [Spatial filtering](../../AGENTS.md#spatial-filtering) section.

## Related collections

The other collections in `utilities` are listed in the [subcatalog guide](../AGENTS.md).
To aggregate by raion or municipality, join to `cadastru/uat2`, which is also
EPSG:4026. The bbox-prefiltered join is in the catalog guide's
[Joins](../../AGENTS.md#joins) section.
