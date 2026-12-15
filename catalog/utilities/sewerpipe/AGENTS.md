# AGENTS.md — Sewer Pipe

## Despre date / О данных / About the data

**RO.** Conductă de canalizare. Conține 10 614 puncte extrase din spațiul de
lucru `utilities` al serverului geodata.gov.md prin WFS 2.0.0 la data de
2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99 / Moldova
TM (EPSG:4026).

**RU.** Канализационная труба. Содержит 10 614 точек, извлечённых из рабочего
пространства `utilities` сервера geodata.gov.md через WFS 2.0.0 от 2026-08-16.
Координаты сохранены в исходной системе MOLDREF99 / Moldova TM (EPSG:4026).

**EN.** Sewer Pipe. Holds 10 614 points extracted from the `utilities`
workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16. Coordinates are kept
in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`10,614` features extracted from `utilities:SewerPipe` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/utilities/sewerpipe/utilities_sewerpipe.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `utilityDeliveryType` | VARCHAR | 2 distinct values; most frequent `collection`, `transport` |
| `warningType` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `pipeDiameter` | BIGINT | 26 distinct values; range 0 to 1,200 |
| `pressure` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `sewerWaterType` | VARCHAR | 3 distinct values; most frequent `combined`, `sanitary`, `storm` |
| `sewerPipeType` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `averageVolume` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `maxCapacity` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `pipeCoatingType` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `pipeMaterialType` | VARCHAR | 9 distinct values; most frequent `PVC`, `terracota`, `asbestos` |
| `pipeShapeType` | VARCHAR | A single value throughout: `circle` |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`utilityDeliveryType`, 2 distinct values, most common first:

| Value | Rows |
|---|---|
| `collection` | 8,957 |
| `None` | 1,533 |
| `transport` | 124 |

`sewerWaterType`, 3 distinct values, most common first:

| Value | Rows |
|---|---|
| `combined` | 10,074 |
| `sanitary` | 502 |
| `storm` | 27 |
| `None` | 11 |

`pipeMaterialType`, 9 distinct values, most common first:

| Value | Rows |
|---|---|
| `None` | 5,980 |
| `PVC` | 2,182 |
| `terracota` | 1,064 |
| `asbestos` | 634 |
| `castIron` | 606 |
| `PE` | 57 |
| `steel` | 56 |
| `reinforcedConcrete` | 19 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 10,613 `MULTILINESTRING`, 1 `POINT`.
- Extent (EPSG:4026): x 116,860 to 234,326 m, y 80,702 to 339,540 m (117.5 × 258.8 km).
- Line length: median 19 m, range 0 m to 9,666 m.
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
- `warningType`, `pressure`, `sewerPipeType`, `averageVolume`, `maxCapacity`, `pipeCoatingType` are empty in every row. The source publishes the columns and no
  values, so treat them as absent.
- `pipeShapeType` carry one value throughout, so they cannot discriminate.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/utilities/sewerpipe/utilities_sewerpipe.parquet');
```

Distribution of `utilityDeliveryType`:

```sql
SELECT "utilityDeliveryType", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/utilities/sewerpipe/utilities_sewerpipe.parquet')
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
