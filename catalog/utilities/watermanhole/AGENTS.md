# AGENTS.md — Water Manhole

## Despre date / О данных / About the data

**RO.** Cămin de apă. Conține 6 849 puncte extrase din spațiul de lucru
`utilities` al serverului geodata.gov.md prin WFS 2.0.0 la data de 2026-08-16.
Coordonatele sunt păstrate în sistemul sursă MOLDREF99 / Moldova TM
(EPSG:4026).

**RU.** Водопроводный колодец. Содержит 6 849 точек, извлечённых из рабочего
пространства `utilities` сервера geodata.gov.md через WFS 2.0.0 от 2026-08-16.
Координаты сохранены в исходной системе MOLDREF99 / Moldova TM (EPSG:4026).

**EN.** Water Manhole. Holds 6 849 points extracted from the `utilities`
workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16. Coordinates are kept
in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`6,849` features extracted from `utilities:WaterManhole` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/utilities/watermanhole/utilities_watermanhole.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `manholeCoverLength` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `manholeType` | VARCHAR | 2 distinct values; most frequent `manhole`, `handhole` |
| `manholeCoverOpeningType` | VARCHAR | A single value throughout: `hooks` |
| `manholeCoverWidth` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `manholeCoverShapeType` | VARCHAR | A single value throughout: `circle` |
| `manholeShaftAccessType` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `manholeShaftMaterialType` | VARCHAR | A single value throughout: `concrete` |
| `manholeShaftHeight` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `manholeShaftLength` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `manholeShaftWidth` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`manholeType`, 2 distinct values, most common first:

| Value | Rows |
|---|---|
| `manhole` | 5,025 |
| `handhole` | 1,824 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 6,848 `POINT`.
- Extent (EPSG:4026): x 116,857 to 239,503 m, y 81,814 to 338,987 m (122.6 × 257.2 km).
<!-- geometry:end -->

<!-- styles:start -->
## Styles

`styles/default.json` is the default style, converted from the publisher's
GeoServer SLD where one exists.

- `styles/type.json` colours by `manholeType`, one colour per value.
<!-- styles:end -->

## Data quality

- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- `manholeCoverLength`, `manholeCoverWidth`, `manholeShaftAccessType`, `manholeShaftHeight`, `manholeShaftLength`, `manholeShaftWidth` are empty in every row. The source publishes the columns and no
  values, so treat them as absent.
- `manholeCoverOpeningType`, `manholeCoverShapeType`, `manholeShaftMaterialType` carry one value throughout, so they cannot discriminate.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/utilities/watermanhole/utilities_watermanhole.parquet');
```

Distribution of `manholeType`:

```sql
SELECT "manholeType", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/utilities/watermanhole/utilities_watermanhole.parquet')
GROUP BY 1 ORDER BY n DESC;
```

Rows carrying geometry. 1 row has a null geometry (Parquet footer
statistics), so filter before a spatial predicate:

```sql
INSTALL spatial; LOAD spatial;

SELECT count(*)
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/utilities/watermanhole/utilities_watermanhole.parquet')
WHERE geometry IS NOT NULL;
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
