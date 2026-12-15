# AGENTS.md — Caroiaj Caroiaj 50000 2013

## Despre date / О данных / About the data

**RO.** Caroiaj 1:50 000, 2013. Conține 71 poligoane extrase din spațiul de
lucru `caroiaj` al serverului geodata.gov.md prin WFS 2.0.0 la data de
2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99 / Moldova
TM (EPSG:4026).

**RU.** Координатная сетка 1:50 000, 2013. Содержит 71 полигонов, извлечённых
из рабочего пространства `caroiaj` сервера geodata.gov.md через WFS 2.0.0 от
2026-08-16. Координаты сохранены в исходной системе MOLDREF99 / Moldova TM
(EPSG:4026).

**EN.** Grid 1:50 000, 2013. Holds 71 polygons extracted from the `caroiaj`
workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16. Coordinates are kept
in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`71` features extracted from `caroiaj:caroiaj_50000_2013` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/caroiaj/grid_50000_2013/caroiaj_caroiaj_50000_2013.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `objectid` | BIGINT | 71 distinct values; range 1 to 71 |
| `sheet_id` | VARCHAR | 71 distinct values, one per row; for example `L-35-02-2-B`, `L-35-02-2-D`, `L-35-02-3-A` |
| `name` | VARCHAR | 70 distinct values; most frequent `COPCEAC`, `ANENII NOI`, `BASARABEASCA` |
| `shape_leng` | DOUBLE | 67 distinct values; range 104,946 to 107,765 |
| `shape_area` | DOUBLE | 67 distinct values; range 6.85938e+08 to 7.25132e+08 |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 71 `MULTIPOLYGON`.
- Extent (EPSG:4026): x 45,787 to 349,076 m, y 12,429 to 375,766 m (303.3 × 363.3 km).
- Polygon area: median 702.89 km², range 686.41 km² to 725.39 km².
<!-- geometry:end -->

## Data quality

- Every row has a geometry: the Parquet footer statistics record no nulls
  in `geometry`.
- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/caroiaj/grid_50000_2013/caroiaj_caroiaj_50000_2013.parquet');
```

## Spatial filtering

The file is Hilbert-ordered and has a `bbox` covering column. Filter on `bbox`
before the exact predicate. The query and its measured speed-up are in the
catalog guide's [Spatial filtering](../../AGENTS.md#spatial-filtering) section.

## Related collections

The other collections in `caroiaj` are listed in the [subcatalog guide](../AGENTS.md).
To aggregate by raion or municipality, join to `cadastru/uat2`, which is also
EPSG:4026. The bbox-prefiltered join is in the catalog guide's
[Joins](../../AGENTS.md#joins) section.
