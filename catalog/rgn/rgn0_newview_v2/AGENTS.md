# AGENTS.md — Puncte ale retelei geodezice nationale de ordinul 0

## Despre date / О данных / About the data

**RO.** Puncte ale retelei geodezice nationale de ordinul 0. Conține 5 puncte
extrase din spațiul de lucru `rgn` al serverului geodata.gov.md prin WFS 2.0.0
la data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99
/ Moldova TM (EPSG:4026).

**RU.** Пункты национальной геодезической сети 0 класса. Содержит 5 точек,
извлечённых из рабочего пространства `rgn` сервера geodata.gov.md через WFS
2.0.0 от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 /
Moldova TM (EPSG:4026).

**EN.** National geodetic network points, order 0. Holds 5 points extracted
from the `rgn` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16.
Coordinates are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`5` features extracted from `rgn:rgn0_newview_v2` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/rgn/rgn0_newview_v2/rgn_rgn0_newview_v2.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `id` | BIGINT | 5 distinct values; range 1 to 5 |
| `Nr. d/o` | BIGINT | 5 distinct values; range 1 to 5 |
| `Denumirea` | VARCHAR | 5 distinct values, one per row; for example `Cheltuitorul Nou`, `Giurgiulesti`, `Otaci` |
| `Număr de lucru` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `Ordinului rețelei` | BIGINT | A single value throughout: `0` |
| `Numărul mărcii` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `Tipul centrului` | VARCHAR | A single value throughout: `Тур` |
| `Starea punctului` | VARCHAR | A single value throughout: `bună` |
| `N99` | DOUBLE | 5 distinct values; range 39,600.9 to 362,746 |
| `E99` | DOUBLE | 5 distinct values; range 152,651 to 324,569 |
| `Cota ellipsoidală` | DOUBLE | 5 distinct values; range 162.117 to 302.884 |
| `Cota Baltică  a.1977` | DOUBLE | 5 distinct values; range 133.036 to 270.211 |
| `Ordinul nivelmentului` | VARCHAR | 2 distinct values; most frequent `II`, `II Baltică` |
| `descriere` | VARCHAR | 5 distinct values |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`id`, 5 distinct values, most common first:

| Value | Rows |
|---|---|
| `1` | 1 |
| `2` | 1 |
| `3` | 1 |
| `4` | 1 |
| `5` | 1 |

`Nr. d/o`, 5 distinct values, most common first:

| Value | Rows |
|---|---|
| `1` | 1 |
| `2` | 1 |
| `3` | 1 |
| `4` | 1 |
| `5` | 1 |

`Denumirea`, 5 distinct values, most common first:

| Value | Rows |
|---|---|
| `Ungheni` | 1 |
| `Otaci` | 1 |
| `Palanca` | 1 |
| `Cheltuitorul Nou` | 1 |
| `Giurgiulesti` | 1 |

`N99`, 5 distinct values, most common first:

| Value | Rows |
|---|---|
| `362745.791` | 1 |
| `239288.114` | 1 |
| `217205.832` | 1 |
| `39600.943` | 1 |
| `142012.891` | 1 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 5 `POINT`.
- Extent (EPSG:4026): x 152,651 to 324,569 m, y 39,601 to 362,746 m (171.9 × 323.1 km).
<!-- geometry:end -->

## Data quality

- Every row has a geometry: the Parquet footer statistics record no nulls
  in `geometry`.
- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- `Număr de lucru`, `Numărul mărcii` are empty in every row. The source publishes the columns and no
  values, so treat them as absent.
- `Ordinului rețelei`, `Tipul centrului`, `Starea punctului` carry one value throughout, so they cannot discriminate.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/rgn/rgn0_newview_v2/rgn_rgn0_newview_v2.parquet');
```

Distribution of `id`:

```sql
SELECT "id", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/rgn/rgn0_newview_v2/rgn_rgn0_newview_v2.parquet')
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
