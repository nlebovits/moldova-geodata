# AGENTS.md — Caroiaj geografic la scara 1:5 000, GK63

## Despre date / О данных / About the data

**RO.** Caroiaj geografic la scara 1:5 000, GK63. Conține 2 772 poligoane
extrase din spațiul de lucru `caroiaj` al serverului geodata.gov.md prin WFS
2.0.0 la data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă
MOLDREF99 / Moldova TM (EPSG:4026).

**RU.** Географическая сетка 1:5 000, Гаусса-Крюгера GK63. Содержит 2 772
полигонов, извлечённых из рабочего пространства `caroiaj` сервера
geodata.gov.md через WFS 2.0.0 от 2026-08-16. Координаты сохранены в исходной
системе MOLDREF99 / Moldova TM (EPSG:4026).

**EN.** Geographic grid 1:5 000, Gauss–Krüger GK63. Holds 2 772 polygons
extracted from the `caroiaj` workspace of geodata.gov.md over WFS 2.0.0 on
2026-08-16. Coordinates are kept in the source system, MOLDREF99 / Moldova TM
(EPSG:4026).

## Overview

`2,772` features extracted from `caroiaj:Caroiaj_5K_GK63` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/caroiaj/grid_5k_gk63/caroiaj_caroiaj_5k_gk63.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `nomencl` | VARCHAR | 2,772 distinct values, one per row; for example `X-29-52-(10)`, `X-29-52-(102)`, `X-29-52-(103)` |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 2,772 `POLYGON`.
- Extent (EPSG:4026): x 103,053 to 337,330 m, y 38,794 to 363,773 m (234.3 × 325.0 km).
- Polygon area: median 5.54 km², range 5.36 km² to 5.66 km².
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
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/caroiaj/grid_5k_gk63/caroiaj_caroiaj_5k_gk63.parquet');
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
