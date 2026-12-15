# AGENTS.md — Caroiaj geografic la scara 1:10 000, GK63

## Despre date / О данных / About the data

**RO.** Caroiaj geografic la scara 1:10 000, GK63. Conține 1 324 poligoane
extrase din spațiul de lucru `caroiaj` al serverului geodata.gov.md prin WFS
2.0.0 la data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă
MOLDREF99 / Moldova TM (EPSG:4026).

**RU.** Географическая сетка 1:10 000, Гаусса-Крюгера GK63. Содержит 1 324
полигонов, извлечённых из рабочего пространства `caroiaj` сервера
geodata.gov.md через WFS 2.0.0 от 2026-08-16. Координаты сохранены в исходной
системе MOLDREF99 / Moldova TM (EPSG:4026).

**EN.** Geographic grid 1:10 000, Gauss–Krüger GK63. Holds 1 324 polygons
extracted from the `caroiaj` workspace of geodata.gov.md over WFS 2.0.0 on
2026-08-16. Coordinates are kept in the source system, MOLDREF99 / Moldova TM
(EPSG:4026).

## Overview

`1,324` features extracted from `caroiaj:Caroiaj_10K_GK63` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/caroiaj/grid_10k_gk63/caroiaj_caroiaj_10k_gk63.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `nomencl` | VARCHAR | 1,324 distinct values, one per row; for example `X-29-52-А-б-1`, `X-29-52-А-б-3`, `X-29-52-А-б-4` |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 1,324 `POLYGON`.
- Extent (EPSG:4026): x 86,562 to 337,382 m, y 36,479 to 370,367 m (250.8 × 333.9 km).
- Polygon area: median 21.95 km², range 21.42 km² to 22.62 km².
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
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/caroiaj/grid_10k_gk63/caroiaj_caroiaj_10k_gk63.parquet');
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
