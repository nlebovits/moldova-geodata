# AGENTS.md — Puncte ale retelei geodezice nationale de ordinul 0

Generated from this collection's own data. Every number below was measured at
generation time and every query was executed before it shipped.

## Ce este / Что это / What this is

**RO.** Puncte ale retelei geodezice nationale de ordinul 0. Conține 5 puncte
extrase din spațiul de lucru `rgn` al serverului geodata.gov.md prin WFS 2.0.0
la data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99
/ Moldova TM (EPSG:4026). Fiind proiectate în metri, `ST_Area` întoarce metri
pătrați, iar un predicat spațial scris pentru un dreptunghi WGS84 nu va găsi
nimic și nu va semnala nicio eroare. Secțiunile de mai jos — interogări,
schemă, note — sunt în engleză.

**RU.** Пункты национальной геодезической сети 0 класса. Содержит 5 точек,
извлечённых из рабочего пространства `rgn` сервера geodata.gov.md через WFS
2.0.0 от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 /
Moldova TM (EPSG:4026). Поскольку координаты проекционные и заданы в метрах,
`ST_Area` возвращает квадратные метры, а пространственный предикат, записанный
для прямоугольника в WGS84, не найдёт ничего и не выдаст ошибки. Разделы ниже
— запросы, схема, примечания — на английском языке.

**EN.** National geodetic network points, order 0. Holds 5 points extracted
from the `rgn` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16.
Coordinates are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).
Being projected in metres, `ST_Area` returns square metres, and a spatial
predicate written against a WGS84 envelope will match nothing without raising
an error. The sections below — queries, schema, notes — are in English.

## Overview

`5` features extracted from `rgn:rgn0_newview_v2` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**: projected, in metres, and
the source's own system. They are not reprojected. `ST_Area` returns square metres
directly, and a spatial predicate written against a WGS84 envelope will match
nothing without raising an error.

## Accessing the data

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/rgn_rgn0_newview_v2/rgn_rgn0_newview_v2.parquet')
LIMIT 10;
```

## Schema & field notes

| Column | Type | Notes |
|---|---|---|
| `id` | BIGINT | 5 distinct values |
| `Nr. d/o` | BIGINT | 5 distinct values |
| `Denumirea` | VARCHAR | 5 distinct values |
| `Număr de lucru` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `Ordinului rețelei` | BIGINT | A single value throughout: `0` |
| `Numărul mărcii` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `Tipul centrului` | VARCHAR | A single value throughout: `Тур` |
| `Starea punctului` | VARCHAR | A single value throughout: `bună` |
| `N99` | DOUBLE | 5 distinct values |
| `E99` | DOUBLE | 5 distinct values |
| `Cota ellipsoidală` | DOUBLE | 5 distinct values |
| `Cota Baltică  a.1977` | DOUBLE | 5 distinct values |
| `Ordinul nivelmentului` | VARCHAR | 2 distinct values |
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

## Data quality & usage notes

- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- `Număr de lucru`, `Numărul mărcii` are empty in every row. The source publishes the columns and no
  values, so treat them as absent rather than as unknown.
- `Ordinului rețelei`, `Tipul centrului`, `Starea punctului` carry one value throughout, so they cannot discriminate.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('rgn_rgn0_newview_v2/rgn_rgn0_newview_v2.parquet');
```

Distribution of `id`:

```sql
SELECT "id", count(*) AS n
FROM read_parquet('rgn_rgn0_newview_v2/rgn_rgn0_newview_v2.parquet')
GROUP BY 1 ORDER BY n DESC;
```

Rows carrying geometry. Some layers hold null geometries, so filter before a
spatial predicate:

```sql
INSTALL spatial; LOAD spatial;

SELECT count(*)
FROM read_parquet('rgn_rgn0_newview_v2/rgn_rgn0_newview_v2.parquet')
WHERE geometry IS NOT NULL;
```

## Use the bbox column

This file is Hilbert-ordered and carries a `bbox` struct with GeoParquet 1.1
covering metadata. That combination makes row groups spatially coherent, so a
bounding-box predicate lets the reader skip most of the file unread.

DuckDB does not apply it for you. Writing it yourself is worth 3-7x on a spatial
query, measured on this catalog:

```sql
INSTALL spatial; LOAD spatial;

-- bbox first, then the exact test on what survives
SELECT count(*)
FROM read_parquet('rgn_rgn0_newview_v2/rgn_rgn0_newview_v2.parquet')
WHERE bbox.xmin >= 200000 AND bbox.xmax <= 210000
  AND bbox.ymin >= 180000 AND bbox.ymax <= 190000
  AND ST_Within(geometry, ST_MakeEnvelope(200000, 180000, 210000, 190000));
```

Coordinates are metres, so those bounds are a 10 km box.

## Related collections

`cadastru_data_uat2` holds the 35 second-level administrative units and is the join
target for anything aggregated by raion or municipality. Both sides are EPSG:4026,
so a spatial join needs no transform. Prefilter on each raion's bounds so the
expensive predicate runs on a fraction of the rows:

```sql
INSTALL spatial; LOAD spatial;

WITH units AS (
  SELECT name, geometry,
         ST_XMin(geometry) x0, ST_YMin(geometry) y0,
         ST_XMax(geometry) x1, ST_YMax(geometry) y1
  FROM read_parquet('cadastru_data_uat2/cadastru_data_uat2.parquet')
)
SELECT u.name, count(*) AS n
FROM read_parquet('rgn_rgn0_newview_v2/rgn_rgn0_newview_v2.parquet') x
JOIN units u
  ON x.bbox.xmin BETWEEN u.x0 AND u.x1
 AND x.bbox.ymin BETWEEN u.y0 AND u.y1
 AND ST_Within(ST_Centroid(x.geometry), u.geometry)
GROUP BY u.name
ORDER BY n DESC;
```

The catalog's own [AGENTS.md](../AGENTS.md) covers the join keys and the quirks
that apply across every collection here.
