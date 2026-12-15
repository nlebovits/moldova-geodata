# AGENTS.md — Puncte ale retelei geodezice nationale de ordinul 2

## Despre date / О данных / About the data

**RO.** Puncte ale retelei geodezice nationale de ordinul 2. Conține 394
puncte extrase din spațiul de lucru `rgn` al serverului geodata.gov.md prin
WFS 2.0.0 la data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă
MOLDREF99 / Moldova TM (EPSG:4026).

**RU.** Пункты национальной геодезической сети 2 класса. Содержит 394 точек,
извлечённых из рабочего пространства `rgn` сервера geodata.gov.md через WFS
2.0.0 от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 /
Moldova TM (EPSG:4026).

**EN.** National geodetic network points, order 2. Holds 394 points extracted
from the `rgn` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16.
Coordinates are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`394` features extracted from `rgn:rgn2_newview_v2` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/rgn/rgn2_newview_v2/rgn_rgn2_newview_v2.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `id` | BIGINT | 394 distinct values; range 1 to 394 |
| `Nr. d/o` | BIGINT | 394 distinct values; range 83 to 476 |
| `Denumirea` | VARCHAR | 386 distinct values; most frequent `Alexandreni`, `Cainari`, `Firladeni` |
| `Număr de lucru` | VARCHAR | 394 distinct values, one per row; for example `100`, `101`, `102` |
| `Ordinului rețelei` | BIGINT | A single value throughout: `2` |
| `Numărul mărcii` | VARCHAR | 225 distinct values; most frequent `10132`, `10428`, `10521` |
| `Tipul centrului` | VARCHAR | 22 distinct values; most frequent `2оп`, `Г.р. 1`, `53оп` |
| `Starea punctului` | VARCHAR | 3 distinct values; most frequent `bună`, `distrus`, `nedepistat` |
| `N99` | DOUBLE | 394 distinct values; range 43,729.2 to 371,278 |
| `E99` | DOUBLE | 394 distinct values; range 69,790.9 to 320,466 |
| `Cota ellipsoidală` | DOUBLE | 393 distinct values; range 39.936 to 422.416 |
| `Cota Baltică  a.1977` | DOUBLE | 394 distinct values; range 8.967 to 390.013 |
| `Ordinul nivelmentului` | VARCHAR | 13 distinct values; most frequent `IV`, `după modelul quasigeoidului`, `II` |
| `descriere` | VARCHAR | 394 distinct values |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`Tipul centrului`, 22 distinct values, most common first:

| Value | Rows |
|---|---|
| `2оп` | 156 |
| `Г.р. 1` | 102 |
| `53оп` | 35 |
| `1оп` | 18 |
| `39оп` | 17 |
| `39` | 12 |
| `53` | 11 |
| `160` | 7 |

`Starea punctului`, 3 distinct values, most common first:

| Value | Rows |
|---|---|
| `bună` | 342 |
| `distrus` | 48 |
| `nedepistat` | 4 |

`Ordinul nivelmentului`, 13 distinct values, most common first:

| Value | Rows |
|---|---|
| `IV` | 208 |
| `după modelul quasigeoidului` | 131 |
| `II` | 26 |
| `III` | 10 |
| `drumuire în vînt de la ordin înalt` | 4 |
| `nivelment geometric, drumuire în vînt` | 4 |
| `nivelment geometric` | 3 |
| `nivelment tehnic` | 2 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 394 `POINT`.
- Extent (EPSG:4026): x 69,791 to 320,466 m, y 43,729 to 371,278 m (250.7 × 327.5 km).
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
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/rgn/rgn2_newview_v2/rgn_rgn2_newview_v2.parquet');
```

Distribution of `Tipul centrului`:

```sql
SELECT "Tipul centrului", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/rgn/rgn2_newview_v2/rgn_rgn2_newview_v2.parquet')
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
