# AGENTS.md — Inundații cu probabilitatea de 0,1%

## Despre date / О данных / About the data

**RO.** Inundații cu probabilitatea de 0,1%. Conține 19 poligoane extrase din
spațiul de lucru `risk` al serverului geodata.gov.md prin WFS 2.0.0 la data de
2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99 / Moldova
TM (EPSG:4026).

**RU.** Затопление с вероятностью 0,1%. Содержит 19 полигонов, извлечённых из
рабочего пространства `risk` сервера geodata.gov.md через WFS 2.0.0 от
2026-08-16. Координаты сохранены в исходной системе MOLDREF99 / Moldova TM
(EPSG:4026).

**EN.** Flooding, 0.1% annual probability. Holds 19 polygons extracted from
the `risk` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16.
Coordinates are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`19` features extracted from `risk:All_rivers_wd_RP1000` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/risk/all_rivers_wd_rp1000/risk_all_rivers_wd_rp1000.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `objectid` | BIGINT | 19 distinct values; range 1 to 19 |
| `river` | VARCHAR | 19 distinct values, one per row; for example `Bic`, `Botna`, `Calmatui` |
| `shape_length` | DOUBLE | 19 distinct values; range 92,147.3 to 2.82932e+06 |
| `shape_area` | DOUBLE | 19 distinct values; range 6.27833e+06 to 1.08401e+09 |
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
| `Lea_Balea` | 1 |
| `Ciuhur` | 1 |
| `Narnova` | 1 |
| `Prut` | 1 |
| `Bic` | 1 |
| `Larga` | 1 |
| `Lapusna` | 1 |
| `SmallTribs` | 1 |

`shape_length`, 19 distinct values, most common first:

| Value | Rows |
|---|---|
| `237053.55975180026` | 1 |
| `92147.34956025645` | 1 |
| `120596.21308455068` | 1 |
| `1594498.380818075` | 1 |
| `217886.96442058068` | 1 |
| `2829319.7592563755` | 1 |
| `204415.35924387007` | 1 |
| `571582.5563926047` | 1 |

`shape_area`, 19 distinct values, most common first:

| Value | Rows |
|---|---|
| `6440052.083904634` | 1 |
| `15249886.468299493` | 1 |
| `75569245.54844055` | 1 |
| `303932524.59438676` | 1 |
| `8700267.486185351` | 1 |
| `6278334.503706571` | 1 |
| `18922827.50599332` | 1 |
| `126495020.013056` | 1 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 18 `MULTIPOLYGON`, 1 `POLYGON`.
- Extent (EPSG:4026): x 68,342 to 344,386 m, y 36,413 to 373,222 m (276.0 × 336.8 km).
- Polygon area: median 15.25 km², range 6.28 km² to 1,083.94 km².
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
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/risk/all_rivers_wd_rp1000/risk_all_rivers_wd_rp1000.parquet');
```

Distribution of `objectid`:

```sql
SELECT "objectid", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/risk/all_rivers_wd_rp1000/risk_all_rivers_wd_rp1000.parquet')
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
