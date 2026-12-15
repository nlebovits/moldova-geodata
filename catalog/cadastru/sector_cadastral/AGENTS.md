# AGENTS.md — Sectoare cadastrale

## Despre date / О данных / About the data

**RO.** Sectoare cadastrale. Conține 21 374 poligoane extrase din spațiul de
lucru `cadastru_data` al serverului geodata.gov.md prin WFS 2.0.0 la data de
2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99 / Moldova
TM (EPSG:4026).

**RU.** Кадастровые кварталы. Содержит 21 374 полигонов, извлечённых из
рабочего пространства `cadastru_data` сервера geodata.gov.md через WFS 2.0.0
от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 / Moldova TM
(EPSG:4026).

**EN.** Cadastral sectors. Holds 21 374 polygons extracted from the
`cadastru_data` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16.
Coordinates are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`21,374` features extracted from `cadastru_data:sector_cadastral` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/cadastru/sector_cadastral/cadastru_data_sector_cadastral.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `codcadastral` | DOUBLE | 21,374 distinct values; range 100,101 to 9.63632e+06 |
| `codcolect` | BIGINT | 10 distinct values; range 0 to 808 |
| `mi_style` | VARCHAR | A single value throughout: `None` |
| `tco` | DOUBLE | 41 distinct values; range 100 to 9,603 |
| `registerdate` | TIMESTAMP | 2,418 distinct values |
| `username` | VARCHAR | 13 distinct values; most frequent `USBABALICIA`, `EFREMENCO`, `USBARACP` |
| `lastchangedate` | TIMESTAMP | 1,518 distinct values |
| `lastchangeuser` | VARCHAR | 7 distinct values; most frequent `USISACL`, `EFREMENCO`, `USBABALICIA` |
| `canmodifiyuser` | VARCHAR | A single value throughout: `USISACL` |
| `approved_status` | BIGINT | 2 distinct values; range 1 to 2 |
| `approved_date` | TIMESTAMP | 376 distinct values |
| `approved_user` | VARCHAR | 3 distinct values; most frequent `USISACL`, `EFREMENCO`, `EFREMENCON` |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`codcolect`, 10 distinct values, most common first:

| Value | Rows |
|---|---|
| `305` | 21,055 |
| `303` | 135 |
| `312` | 113 |
| `503` | 56 |
| `404` | 4 |
| `0` | 3 |
| `201` | 3 |
| `402` | 2 |

`username`, 13 distinct values, most common first:

| Value | Rows |
|---|---|
| `USBABALICIA` | 13,961 |
| `EFREMENCO` | 1,657 |
| `USBARACP` | 1,634 |
| `USISACL` | 923 |
| `COLESNICOVAG` | 689 |
| `GUTUR` | 535 |
| `KONEVAI` | 503 |
| `VEAZOVAIAT` | 434 |

`lastchangeuser`, 7 distinct values, most common first:

| Value | Rows |
|---|---|
| `USISACL` | 18,482 |
| `EFREMENCO` | 2,455 |
| `USBABALICIA` | 191 |
| `USBARACP` | 121 |
| `CULMINSCHIL` | 57 |
| `KONEVAI` | 38 |
| `EFREMENCON` | 29 |
| `None` | 1 |

`approved_status`, 2 distinct values, most common first:

| Value | Rows |
|---|---|
| `1` | 21,371 |
| `2` | 3 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 21,322 `POLYGON`, 43 `MULTIPOLYGON`, 9 `GEOMETRYCOLLECTION`.
- Extent (EPSG:4026): x 67,616 to 335,580 m, y 36,481 to 373,131 m (268.0 × 336.7 km).
- Polygon area: median 1.10 km², range 4,950 m² to 51.93 km².
<!-- geometry:end -->

## Data quality

- Every row has a geometry: the Parquet footer statistics record no nulls
  in `geometry`.
- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- `mi_style`, `canmodifiyuser` carry one value throughout, so they cannot discriminate.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/cadastru/sector_cadastral/cadastru_data_sector_cadastral.parquet');
```

Distribution of `codcolect`:

```sql
SELECT "codcolect", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/cadastru/sector_cadastral/cadastru_data_sector_cadastral.parquet')
GROUP BY 1 ORDER BY n DESC;
```

## Spatial filtering

The file is Hilbert-ordered and has a `bbox` covering column. Filter on `bbox`
before the exact predicate. The query and its measured speed-up are in the
catalog guide's [Spatial filtering](../../AGENTS.md#spatial-filtering) section.

## Related collections

The other collections in `cadastru` are listed in the [subcatalog guide](../AGENTS.md).
To aggregate by raion or municipality, join to `cadastru/uat2`, which is also
EPSG:4026. The bbox-prefiltered join is in the catalog guide's
[Joins](../../AGENTS.md#joins) section.
