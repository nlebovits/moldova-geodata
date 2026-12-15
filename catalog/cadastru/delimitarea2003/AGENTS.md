# AGENTS.md — Delimitarea (anul 2003)

## Despre date / О данных / About the data

**RO.** Delimitarea (anul 2003). Conține 62 665 poligoane extrase din spațiul
de lucru `cadastru_data` al serverului geodata.gov.md prin WFS 2.0.0 la data
de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99 /
Moldova TM (EPSG:4026).

**RU.** Разграничение (2003 год). Содержит 62 665 полигонов, извлечённых из
рабочего пространства `cadastru_data` сервера geodata.gov.md через WFS 2.0.0
от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 / Moldova TM
(EPSG:4026).

**EN.** Delimitation (2003). Holds 62 665 polygons extracted from the
`cadastru_data` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16.
Coordinates are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`62,665` features extracted from `cadastru_data:delimitarea2003` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/cadastru/delimitarea2003/cadastru_data_delimitarea2003.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `id` | BIGINT | 62,665 distinct values; range 1 to 62,665 |
| `fid` | BIGINT | 62,665 distinct values; range 1 to 62,665 |
| `codcadastr` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `codtip_name` | VARCHAR | 2 distinct values |
| `nrtitul` | VARCHAR | 1,252 distinct values; most frequent `1`, `2`, `3` |
| `codtip` | BIGINT | 2 distinct values; range 20 to 25 |
| `suprafata` | DOUBLE | 47,827 distinct values; range 0.004 to 3,604.85 |
| `type_style` | BIGINT | 2 distinct values. **The source publishes no code list**, so the meaning is unknown |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`codtip_name`, 2 distinct values, most common first:

| Value | Rows |
|---|---|
| `Proprietatea Autorităţii Publice Locale` | 45,456 |
| `Proprietatea Autorităţii Publice Centrale` | 17,209 |

`codtip`, 2 distinct values, most common first:

| Value | Rows |
|---|---|
| `25` | 45,456 |
| `20` | 17,209 |

`type_style`, 2 distinct values, most common first:

| Value | Rows |
|---|---|
| `2` | 45,456 |
| `1` | 17,209 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 62,629 `MULTIPOLYGON`, 23 `GEOMETRYCOLLECTION`, 13 `POLYGON`.
- Extent (EPSG:4026): x 67,808 to 335,625 m, y 36,714 to 373,123 m (267.8 × 336.4 km).
- Polygon area: median 31,112 m², range 40 m² to 36.05 km².
<!-- geometry:end -->

## Data quality

- Every row has a geometry: the Parquet footer statistics record no nulls
  in `geometry`.
- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- `codcadastr` are empty in every row. The source publishes the columns and no
  values, so treat them as absent.
- `type_style` carry codes the source never defines. They are preserved verbatim
  without interpretation.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/cadastru/delimitarea2003/cadastru_data_delimitarea2003.parquet');
```

Distribution of `codtip_name`:

```sql
SELECT "codtip_name", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/cadastru/delimitarea2003/cadastru_data_delimitarea2003.parquet')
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
