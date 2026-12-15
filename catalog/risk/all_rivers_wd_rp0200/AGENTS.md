# AGENTS.md — Inundații cu probabilitatea de 0,5%

## Despre date / О данных / About the data

**RO.** Inundații cu probabilitatea de 0,5%. Conține 19 poligoane extrase din
spațiul de lucru `risk` al serverului geodata.gov.md prin WFS 2.0.0 la data de
2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99 / Moldova
TM (EPSG:4026).

**RU.** Затопление с вероятностью 0,5%. Содержит 19 полигонов, извлечённых из
рабочего пространства `risk` сервера geodata.gov.md через WFS 2.0.0 от
2026-08-16. Координаты сохранены в исходной системе MOLDREF99 / Moldova TM
(EPSG:4026).

**EN.** Flooding, 0.5% annual probability. Holds 19 polygons extracted from
the `risk` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16.
Coordinates are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`19` features extracted from `risk:All_rivers_wd_RP0200` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/risk/all_rivers_wd_rp0200/risk_all_rivers_wd_rp0200.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `objectid` | BIGINT | 19 distinct values; range 1 to 19 |
| `river` | VARCHAR | 19 distinct values, one per row; for example `Bic`, `Botna`, `Calmatui` |
| `shape_length` | DOUBLE | 19 distinct values; range 89,420.8 to 3.09338e+06 |
| `shape_area` | DOUBLE | 19 distinct values; range 5.40006e+06 to 1.04855e+09 |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`objectid`, 19 distinct values, most common first:

| Value | Rows |
|---|---|
| `1` | 1 |
| `2` | 1 |
| `3` | 1 |
| `4` | 1 |
| `5` | 1 |
| `6` | 1 |
| `7` | 1 |
| `8` | 1 |

`river`, 19 distinct values, most common first:

| Value | Rows |
|---|---|
| `Ciuhur` | 1 |
| `Narnova` | 1 |
| `Dniester` | 1 |
| `Lopatnic` | 1 |
| `Bic` | 1 |
| `Lea_Balea` | 1 |
| `Ichel` | 1 |
| `Prut` | 1 |

`shape_length`, 19 distinct values, most common first:

| Value | Rows |
|---|---|
| `217430.53995727468` | 1 |
| `164512.40667314405` | 1 |
| `3093379.476594137` | 1 |
| `118300.214323223` | 1 |
| `119587.67675492776` | 1 |
| `127540.20574665049` | 1 |
| `214227.62839938528` | 1 |
| `89420.77098323997` | 1 |

`shape_area`, 19 distinct values, most common first:

| Value | Rows |
|---|---|
| `12231808.195849778` | 1 |
| `90479482.87279989` | 1 |
| `15676869.402458666` | 1 |
| `7819401.83358368` | 1 |
| `5466708.303945726` | 1 |
| `282314654.4612433` | 1 |
| `652738090.057831` | 1 |
| `6486352.0813309075` | 1 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 19 `MULTIPOLYGON`.
- Extent (EPSG:4026): x 68,427 to 344,380 m, y 36,413 to 373,222 m (276.0 × 336.8 km).
- Polygon area: median 13.66 km², range 5.40 km² to 1,048.48 km².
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
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/risk/all_rivers_wd_rp0200/risk_all_rivers_wd_rp0200.parquet');
```

Distribution of `objectid`:

```sql
SELECT "objectid", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/risk/all_rivers_wd_rp0200/risk_all_rivers_wd_rp0200.parquet')
GROUP BY 1 ORDER BY n DESC;
```

## Spatial filtering

The file is Hilbert-ordered and has a `bbox` covering column. Filter on `bbox`
before the exact predicate. The query and its measured speed-up are in the
catalog guide's [Spatial filtering](../../AGENTS.md#spatial-filtering) section.

## Related collections

The other collections in `risk` are listed in the [subcatalog guide](../AGENTS.md).
To aggregate by raion or municipality, join to `cadastru/uat2`, which is also
EPSG:4026. The bbox-prefiltered join is in the catalog guide's
[Joins](../../AGENTS.md#joins) section.
