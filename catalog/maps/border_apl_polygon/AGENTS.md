# AGENTS.md — Map 1:50 000: Administrative borders (polygon)

## Despre date / О данных / About the data

**RO.** Harta 1:50 000: Limite administrative (poligon). Conține 35 poligoane
extrase din spațiul de lucru `maps` al serverului geodata.gov.md prin WFS
2.0.0 la data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă
MOLDREF99 / Moldova TM (EPSG:4026).

**RU.** Карта 1:50 000: Административные границы (полигон). Содержит 35
полигонов, извлечённых из рабочего пространства `maps` сервера geodata.gov.md
через WFS 2.0.0 от 2026-08-16. Координаты сохранены в исходной системе
MOLDREF99 / Moldova TM (EPSG:4026).

**EN.** Map 1:50 000: Administrative borders (polygon). Holds 35 polygons
extracted from the `maps` workspace of geodata.gov.md over WFS 2.0.0 on
2026-08-16. Coordinates are kept in the source system, MOLDREF99 / Moldova TM
(EPSG:4026).

## Overview

`35` features extracted from `maps:Border_APL_polygon` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/maps/border_apl_polygon/maps_border_apl_polygon.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `gid` | BIGINT | 35 distinct values; range 1 to 35 |
| `gname` | VARCHAR | 35 distinct values, one per row; for example `UTA Gagauzia`, `mun. Balti`, `mun. Chisinau` |
| `geometry` | GEOMETRY('OGC:CRS84') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 35 `MULTIPOLYGON`.
- Extent (EPSG:4026): x 67,618 to 335,583 m, y 36,448 to 373,135 m (268.0 × 336.7 km).
- Polygon area: median 848.34 km², range 77.58 km² to 1,847.27 km².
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
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/maps/border_apl_polygon/maps_border_apl_polygon.parquet');
```

## Spatial filtering

The file is Hilbert-ordered and has a `bbox` covering column. Filter on `bbox`
before the exact predicate. The query and its measured speed-up are in the
catalog guide's [Spatial filtering](../../AGENTS.md#spatial-filtering) section.

## Related collections

The other collections in `maps` are listed in the [subcatalog guide](../AGENTS.md).
To aggregate by raion or municipality, join to `cadastru/uat2`, which is also
EPSG:4026. The bbox-prefiltered join is in the catalog guide's
[Joins](../../AGENTS.md#joins) section.
