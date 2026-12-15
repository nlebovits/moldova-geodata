# AGENTS.md — Caroiaj geografic la scara 1:10 000, GK42, VISHAGI

## Despre date / О данных / About the data

**RO.** Caroiaj geografic la scara 1:10 000, GK42, VISHAGI. Conține 388
poligoane extrase din spațiul de lucru `caroiaj` al serverului geodata.gov.md
prin WFS 2.0.0 la data de 2026-08-16. Coordonatele sunt păstrate în sistemul
sursă MOLDREF99 / Moldova TM (EPSG:4026).

**RU.** Географическая сетка 1:10 000, Гаусса-Крюгера GK42, VISHAGI. Содержит
388 полигонов, извлечённых из рабочего пространства `caroiaj` сервера
geodata.gov.md через WFS 2.0.0 от 2026-08-16. Координаты сохранены в исходной
системе MOLDREF99 / Moldova TM (EPSG:4026).

**EN.** Geographic grid 1:10 000, Gauss–Krüger GK42, VISHAGI. Holds 388
polygons extracted from the `caroiaj` workspace of geodata.gov.md over WFS
2.0.0 on 2026-08-16. Coordinates are kept in the source system, MOLDREF99 /
Moldova TM (EPSG:4026).

## Overview

`388` features extracted from `caroiaj:Caroiaj_10K_GK42_VISHAGI` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/caroiaj/grid_10k_gk42_vishagi/caroiaj_caroiaj_10k_gk42_vishagi.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `nomencl` | VARCHAR | 388 distinct values, one per row; for example `L-35-10-А-а-1`, `L-35-10-А-а-2`, `L-35-10-А-а-3` |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 388 `POLYGON`.
- Extent (EPSG:4026): x 123,210 to 297,724 m, y 67,979 to 336,700 m (174.5 × 268.7 km).
- Polygon area: median 21.75 km², range 21.55 km² to 22.51 km².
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
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/caroiaj/grid_10k_gk42_vishagi/caroiaj_caroiaj_10k_gk42_vishagi.parquet');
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
