# AGENTS.md — Combatere daunatorilio pentru 2020 (aerian)

## Despre date / О данных / About the data

**RO.** Combatere daunatorilio pentru 2020 (aerian). Conține 91 poligoane
extrase din spațiul de lucru `moldsilva` al serverului geodata.gov.md prin WFS
2.0.0 la data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă
MOLDREF99 / Moldova TM (EPSG:4026).

**RU.** Борьба с вредителями, 2020 (с воздуха). Содержит 91 полигонов,
извлечённых из рабочего пространства `moldsilva` сервера geodata.gov.md через
WFS 2.0.0 от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 /
Moldova TM (EPSG:4026).

**EN.** Pest control, 2020 (aerial). Holds 91 polygons extracted from the
`moldsilva` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16.
Coordinates are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`91` features extracted from `moldsilva:combaterea_daunatori_2020` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/moldsilva/combaterea_daunatori_2020/moldsilva_combaterea_daunatori_2020.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `ocolul_silvic` | VARCHAR | 4 distinct values; most frequent `OS Anenii Noi`, `OS Căpriana`, `OS Cărpineni` |
| `parcela` | BIGINT | 53 distinct values; range 6 to 67 |
| `suprafata` | VARCHAR | 91 distinct values, one per row; for example `100.3 ha`, `102.19 ha`, `103.43 ha` |
| `amenintare` | BIGINT | 8 distinct values; range 33 to 140 |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`ocolul_silvic`, 4 distinct values, most common first:

| Value | Rows |
|---|---|
| `OS Anenii Noi` | 32 |
| `OS Căpriana` | 26 |
| `OS Cărpineni` | 17 |
| `RN Plaiul Fagului` | 16 |

`amenintare`, 8 distinct values, most common first:

| Value | Rows |
|---|---|
| `87` | 26 |
| `53` | 19 |
| `140` | 18 |
| `54` | 16 |
| `40` | 6 |
| `39` | 4 |
| `33` | 1 |
| `43` | 1 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 91 `MULTIPOLYGON`.
- Extent (EPSG:4026): x 170,349 to 259,357 m, y 174,930 to 241,386 m (89.0 × 66.5 km).
- Polygon area: median 0.81 km², range 0.21 km² to 1.60 km².
<!-- geometry:end -->

<!-- styles:start -->
## Styles

`styles/default.json` is the default style, converted from the publisher's
GeoServer SLD where one exists.

- `styles/district.json` colours by `ocolul_silvic`, one colour per value.
<!-- styles:end -->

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
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/moldsilva/combaterea_daunatori_2020/moldsilva_combaterea_daunatori_2020.parquet');
```

Distribution of `ocolul_silvic`:

```sql
SELECT "ocolul_silvic", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/moldsilva/combaterea_daunatori_2020/moldsilva_combaterea_daunatori_2020.parquet')
GROUP BY 1 ORDER BY n DESC;
```

## Spatial filtering

The file is Hilbert-ordered and has a `bbox` covering column. Filter on `bbox`
before the exact predicate. The query and its measured speed-up are in the
catalog guide's [Spatial filtering](../../AGENTS.md#spatial-filtering) section.

## Related collections

The other collections in `moldsilva` are listed in the [subcatalog guide](../AGENTS.md).
To aggregate by raion or municipality, join to `cadastru/uat2`, which is also
EPSG:4026. The bbox-prefiltered join is in the catalog guide's
[Joins](../../AGENTS.md#joins) section.
