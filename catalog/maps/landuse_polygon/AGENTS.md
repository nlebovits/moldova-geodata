# AGENTS.md — Map 1:50 000: Landuse (area)

## Despre date / О данных / About the data

**RO.** Harta 1:50 000: Folosința terenului (suprafață). Conține 40 529
poligoane extrase din spațiul de lucru `maps` al serverului geodata.gov.md
prin WFS 2.0.0 la data de 2026-08-16. Coordonatele sunt păstrate în sistemul
sursă MOLDREF99 / Moldova TM (EPSG:4026).

**RU.** Карта 1:50 000: Землепользование (площадь). Содержит 40 529 полигонов,
извлечённых из рабочего пространства `maps` сервера geodata.gov.md через WFS
2.0.0 от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 /
Moldova TM (EPSG:4026).

**EN.** Map 1:50 000: Landuse (area). Holds 40 529 polygons extracted from the
`maps` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16. Coordinates
are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`40,529` features extracted from `maps:Landuse_polygon` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/maps/landuse_polygon/maps_landuse_polygon.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `layer_code` | BIGINT | 38 distinct values. **The source publishes no code list**, so the meaning is unknown |
| `species` | VARCHAR | 2 distinct values; most frequent `тута`, `тут.` |
| `geometry` | GEOMETRY('OGC:CRS84') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`species`, 2 distinct values, most common first:

| Value | Rows |
|---|---|
| `None` | 40,524 |
| `тута` | 4 |
| `тут.` | 1 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 40,529 `POLYGON`.
- Extent (EPSG:4026): x 68,024 to 336,407 m, y 35,976 to 373,641 m (268.4 × 337.7 km).
- Polygon area: median 66,963 m², range 0 m² to 196.66 km².
<!-- geometry:end -->

## Data quality

- Every row has a geometry: the Parquet footer statistics record no nulls
  in `geometry`.
- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- `layer_code` carry codes the source never defines. They are preserved verbatim
  without interpretation.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/maps/landuse_polygon/maps_landuse_polygon.parquet');
```

Distribution of `species`:

```sql
SELECT "species", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/maps/landuse_polygon/maps_landuse_polygon.parquet')
GROUP BY 1 ORDER BY n DESC;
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
