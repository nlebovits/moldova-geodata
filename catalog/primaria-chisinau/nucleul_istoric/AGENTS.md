# AGENTS.md — Nucleul Istoric mun. Chisinau

## Despre date / О данных / About the data

**RO.** Nucleul Istoric mun. Chisinau. Conține 1 poligoane extrase din spațiul
de lucru `primaria_chisinau` al serverului geodata.gov.md prin WFS 2.0.0 la
data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99 /
Moldova TM (EPSG:4026).

**RU.** Исторический центр мун. Кишинёв. Содержит 1 полигонов, извлечённых из
рабочего пространства `primaria_chisinau` сервера geodata.gov.md через WFS
2.0.0 от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 /
Moldova TM (EPSG:4026).

**EN.** Historic core, Chișinău municipality. Holds 1 polygons extracted from
the `primaria_chisinau` workspace of geodata.gov.md over WFS 2.0.0 on
2026-08-16. Coordinates are kept in the source system, MOLDREF99 / Moldova TM
(EPSG:4026).

## Overview

`1` features extracted from `primaria_chisinau:nucleul_istoric` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/primaria-chisinau/nucleul_istoric/primaria_chisinau_nucleul_istoric.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `fid` | BIGINT | A single value throughout: `1` |
| `mi_prinx` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `area` | BIGINT | A single value throughout: `7067736` |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 1 `MULTIPOLYGON`.
- Extent (EPSG:4026): x 231,577 to 234,686 m, y 207,915 to 211,558 m (3.1 × 3.6 km).
- Polygon area: median 7.07 km², range 7.07 km² to 7.07 km².
<!-- geometry:end -->

## Data quality

- Every row has a geometry: the Parquet footer statistics record no nulls
  in `geometry`.
- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- `mi_prinx` are empty in every row. The source publishes the columns and no
  values, so treat them as absent.
- `fid`, `area` carry one value throughout, so they cannot discriminate.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/primaria-chisinau/nucleul_istoric/primaria_chisinau_nucleul_istoric.parquet');
```

## Spatial filtering

The file is Hilbert-ordered and has a `bbox` covering column. Filter on `bbox`
before the exact predicate. The query and its measured speed-up are in the
catalog guide's [Spatial filtering](../../AGENTS.md#spatial-filtering) section.

## Related collections

The other collections in `primaria-chisinau` are listed in the [subcatalog guide](../AGENTS.md).
To aggregate by raion or municipality, join to `cadastru/uat2`, which is also
EPSG:4026. The bbox-prefiltered join is in the catalog guide's
[Joins](../../AGENTS.md#joins) section.
