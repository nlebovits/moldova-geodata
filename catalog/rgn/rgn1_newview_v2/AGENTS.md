# AGENTS.md — Puncte ale retelei geodezice nationale de ordinul 1

## Despre date / О данных / About the data

**RO.** Puncte ale retelei geodezice nationale de ordinul 1. Conține 77 puncte
extrase din spațiul de lucru `rgn` al serverului geodata.gov.md prin WFS 2.0.0
la data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99
/ Moldova TM (EPSG:4026).

**RU.** Пункты национальной геодезической сети 1 класса. Содержит 77 точек,
извлечённых из рабочего пространства `rgn` сервера geodata.gov.md через WFS
2.0.0 от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 /
Moldova TM (EPSG:4026).

**EN.** National geodetic network points, order 1. Holds 77 points extracted
from the `rgn` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16.
Coordinates are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`77` features extracted from `rgn:rgn1_newview_v2` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/rgn/rgn1_newview_v2/rgn_rgn1_newview_v2.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `id` | BIGINT | 77 distinct values; range 1 to 77 |
| `Nr. d/o` | BIGINT | 77 distinct values; range 6 to 82 |
| `Denumirea` | VARCHAR | 77 distinct values, one per row; for example `Alexandru cel Bun`, `Alexeevca`, `Badicul Moldovenesc 1` |
| `Număr de lucru` | BIGINT | 77 distinct values; range 1 to 88 |
| `Ordinului rețelei` | BIGINT | A single value throughout: `1` |
| `Numărul mărcii` | BIGINT | 31 distinct values; range 1,375 to 59,567 |
| `Tipul centrului` | VARCHAR | 12 distinct values; most frequent `2оп`, `1оп`, `Г.р. 1` |
| `Starea punctului` | VARCHAR | 2 distinct values; most frequent `bună`, `distrus` |
| `N99` | DOUBLE | 77 distinct values; range 42,644.1 to 366,741 |
| `E99` | DOUBLE | 77 distinct values; range 73,799.5 to 306,603 |
| `Cota ellipsoidală` | DOUBLE | 77 distinct values; range 102.096 to 460.737 |
| `Cota Baltică  a.1977` | DOUBLE | 77 distinct values; range 70.4 to 428.221 |
| `Ordinul nivelmentului` | VARCHAR | 7 distinct values; most frequent `IV`, `după modelul quasigeoidului`, `II` |
| `descriere` | VARCHAR | 77 distinct values |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`Tipul centrului`, 12 distinct values, most common first:

| Value | Rows |
|---|---|
| `2оп` | 22 |
| `1оп` | 21 |
| `Г.р. 1` | 16 |
| `39оп` | 6 |
| `53оп` | 3 |
| `39` | 2 |
| `53` | 2 |
| `1` | 1 |

`Starea punctului`, 2 distinct values, most common first:

| Value | Rows |
|---|---|
| `bună` | 71 |
| `distrus` | 6 |

`Ordinul nivelmentului`, 7 distinct values, most common first:

| Value | Rows |
|---|---|
| `IV` | 44 |
| `după modelul quasigeoidului` | 21 |
| `II` | 4 |
| `III` | 4 |
| `IV Baltică` | 2 |
| `II Baltică` | 1 |
| `nivelment trigonometric` | 1 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 77 `POINT`.
- Extent (EPSG:4026): x 73,799 to 306,603 m, y 42,644 to 366,741 m (232.8 × 324.1 km).
<!-- geometry:end -->

<!-- styles:start -->
## Styles

`styles/default.json` is the default style, converted from the publisher's
GeoServer SLD where one exists.

- `styles/condition.json` colours by `Starea punctului`, one colour per value.
<!-- styles:end -->

## Data quality

- Every row has a geometry: the Parquet footer statistics record no nulls
  in `geometry`.
- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- `Ordinului rețelei` carry one value throughout, so they cannot discriminate.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/rgn/rgn1_newview_v2/rgn_rgn1_newview_v2.parquet');
```

Distribution of `Tipul centrului`:

```sql
SELECT "Tipul centrului", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/rgn/rgn1_newview_v2/rgn_rgn1_newview_v2.parquet')
GROUP BY 1 ORDER BY n DESC;
```

## Spatial filtering

The file is Hilbert-ordered and has a `bbox` covering column. Filter on `bbox`
before the exact predicate. The query and its measured speed-up are in the
catalog guide's [Spatial filtering](../../AGENTS.md#spatial-filtering) section.

## Related collections

The other collections in `rgn` are listed in the [subcatalog guide](../AGENTS.md).
To aggregate by raion or municipality, join to `cadastru/uat2`, which is also
EPSG:4026. The bbox-prefiltered join is in the catalog guide's
[Joins](../../AGENTS.md#joins) section.
