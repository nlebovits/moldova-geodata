# AGENTS.md — Caroiaj geografic la scara 1:5 000, GK42

## Despre date / О данных / About the data

**RO.** Caroiaj geografic la scara 1:5 000, GK42. Conține 139 poligoane
extrase din spațiul de lucru `caroiaj` al serverului geodata.gov.md prin WFS
2.0.0 la data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă
MOLDREF99 / Moldova TM (EPSG:4026).

**RU.** Географическая сетка 1:5 000, Гаусса-Крюгера GK42. Содержит 139
полигонов, извлечённых из рабочего пространства `caroiaj` сервера
geodata.gov.md через WFS 2.0.0 от 2026-08-16. Координаты сохранены в исходной
системе MOLDREF99 / Moldova TM (EPSG:4026).

**EN.** Geographic grid 1:5 000, Gauss–Krüger GK42. Holds 139 polygons
extracted from the `caroiaj` workspace of geodata.gov.md over WFS 2.0.0 on
2026-08-16. Coordinates are kept in the source system, MOLDREF99 / Moldova TM
(EPSG:4026).

## Overview

`139` features extracted from `caroiaj:Caroiaj_5K_GK42` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/caroiaj/grid_5k_gk42/caroiaj_caroiaj_5k_gk42.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `nomencl` | VARCHAR | 4 distinct values; most frequent `M-35-140`, `M-35-128`, `M-35-139` |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`nomencl`, 4 distinct values, most common first:

| Value | Rows |
|---|---|
| `M-35-140` | 83 |
| `M-35-128` | 24 |
| `M-35-139` | 20 |
| `M-35-127` | 12 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 139 `POLYGON`.
- Extent (EPSG:4026): x 128,232 to 156,254 m, y 332,152 to 369,496 m (28.0 × 37.3 km).
- Polygon area: median 5.38 km², range 5.36 km² to 5.39 km².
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
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/caroiaj/grid_5k_gk42/caroiaj_caroiaj_5k_gk42.parquet');
```

Distribution of `nomencl`:

```sql
SELECT "nomencl", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/caroiaj/grid_5k_gk42/caroiaj_caroiaj_5k_gk42.parquet')
GROUP BY 1 ORDER BY n DESC;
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
