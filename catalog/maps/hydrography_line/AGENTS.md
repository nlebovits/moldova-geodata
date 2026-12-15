# AGENTS.md — Map 1:50 000: Hydrography (line)

## Despre date / О данных / About the data

**RO.** Harta 1:50 000: Hidrografie (linie). Conține 18 461 linii extrase din
spațiul de lucru `maps` al serverului geodata.gov.md prin WFS 2.0.0 la data de
2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99 / Moldova
TM (EPSG:4026).

**RU.** Карта 1:50 000: Гидрография (линия). Содержит 18 461 линий,
извлечённых из рабочего пространства `maps` сервера geodata.gov.md через WFS
2.0.0 от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 /
Moldova TM (EPSG:4026).

**EN.** Map 1:50 000: Hydrography (line). Holds 18 461 lines extracted from
the `maps` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16.
Coordinates are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`18,461` features extracted from `maps:Hydrography_line` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/maps/hydrography_line/maps_hydrography_line.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `layer_code` | BIGINT | 18 distinct values. **The source publishes no code list**, so the meaning is unknown |
| `name` | VARCHAR | 13 distinct values; most frequent `Белоч`, `Одая`, `Каменка` |
| `name_rum` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `geometry` | GEOMETRY('OGC:CRS84') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`layer_code`, 18 distinct values, most common first:

| Value | Rows |
|---|---|
| `3009` | 7,271 |
| `3005` | 6,028 |
| `3018` | 2,432 |
| `3006` | 1,279 |
| `3019` | 936 |
| `3010` | 122 |
| `3029` | 92 |
| `3028` | 87 |

`name`, 13 distinct values, most common first:

| Value | Rows |
|---|---|
| `None` | 18,432 |
| `Белоч` | 4 |
| `Одая` | 4 |
| `Каменка` | 3 |
| `Окна` | 3 |
| `Сухой Ягорлык` | 3 |
| `Ягорлык` | 3 |
| `Малина` | 2 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 18,461 `LINESTRING`.
- Extent (EPSG:4026): x 68,078 to 335,279 m, y 36,905 to 373,198 m (267.2 × 336.3 km).
- Line length: median 592 m, range 0 m to 62.31 km.
<!-- geometry:end -->

## Data quality

- Every row has a geometry: the Parquet footer statistics record no nulls
  in `geometry`.
- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- `name_rum` are empty in every row. The source publishes the columns and no
  values, so treat them as absent.
- `layer_code` carry codes the source never defines. They are preserved verbatim
  without interpretation.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/maps/hydrography_line/maps_hydrography_line.parquet');
```

Distribution of `layer_code`:

```sql
SELECT "layer_code", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/maps/hydrography_line/maps_hydrography_line.parquet')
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
