# AGENTS.md — Rgn Pgtgeo Old

Generated from this collection's own data. Every number below was measured at
generation time and every query was executed before it shipped.

## Ce este / Что это / What this is

**RO.** pgtgeo-old. Conține 36 673 puncte extrase din spațiul de lucru `rgn`
al serverului geodata.gov.md prin WFS 2.0.0 la data de 2026-08-16.
Coordonatele sunt păstrate în sistemul sursă MOLDREF99 / Moldova TM
(EPSG:4026). Fiind proiectate în metri, `ST_Area` întoarce metri pătrați, iar
un predicat spațial scris pentru un dreptunghi WGS84 nu va găsi nimic și nu va
semnala nicio eroare. Secțiunile de mai jos — interogări, schemă, note — sunt
în engleză.

**RU.** pgtgeo-old. Содержит 36 673 точек, извлечённых из рабочего
пространства `rgn` сервера geodata.gov.md через WFS 2.0.0 от 2026-08-16.
Координаты сохранены в исходной системе MOLDREF99 / Moldova TM (EPSG:4026).
Поскольку координаты проекционные и заданы в метрах, `ST_Area` возвращает
квадратные метры, а пространственный предикат, записанный для прямоугольника в
WGS84, не найдёт ничего и не выдаст ошибки. Разделы ниже — запросы, схема,
примечания — на английском языке.

**EN.** pgtgeo-old. Holds 36 673 points extracted from the `rgn` workspace of
geodata.gov.md over WFS 2.0.0 on 2026-08-16. Coordinates are kept in the
source system, MOLDREF99 / Moldova TM (EPSG:4026). Being projected in metres,
`ST_Area` returns square metres, and a spatial predicate written against a
WGS84 envelope will match nothing without raising an error. The sections below
— queries, schema, notes — are in English.

## Overview

`36,673` features extracted from `rgn:pgtgeo-old` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**: projected, in metres, and
the source's own system. They are not reprojected. `ST_Area` returns square metres
directly, and a spatial predicate written against a WGS84 envelope will match
nothing without raising an error.

## Accessing the data

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/rgn_pgtgeo_old/rgn_pgtgeo_old.parquet')
LIMIT 10;
```

## Schema & field notes

| Column | Type | Notes |
|---|---|---|
| `idpct` | BIGINT | 36,673 distinct values |
| `nrserv` | VARCHAR | 19,573 distinct values |
| `denumpropr` | VARCHAR | 1,636 distinct values |
| `nrmarc` | VARCHAR | 1,370 distinct values |
| `tipcent` | VARCHAR | 159 distinct values |
| `starea` | VARCHAR | 5 distinct values |
| `clasa` | VARCHAR | 34 distinct values |
| `locatia` | VARCHAR | 11,632 distinct values |
| `abris` | VARCHAR | 11,731 distinct values |
| `e` | DOUBLE | 31,318 distinct values |
| `n` | DOUBLE | 31,958 distinct values |
| `hn` | DOUBLE | 30,647 distinct values |
| `codclasniv` | BIGINT | 24 distinct values |
| `codlucru` | BIGINT | 9,542 distinct values |
| `n99` | DOUBLE | 35,731 distinct values |
| `e99` | DOUBLE | 35,578 distinct values |
| `he` | DOUBLE | 22,166 distinct values |
| `hemet` | BIGINT | 3 distinct values |
| `codclasne9` | BIGINT | 32 distinct values. **The source publishes no code list**, so the meaning is unknown |
| `registerda` | VARCHAR | 144 distinct values |
| `username` | VARCHAR | 5 distinct values |
| `lastchange` | VARCHAR | 82 distinct values |
| `lastchan_1` | VARCHAR | 5 distinct values |
| `name` | VARCHAR | 561 distinct values |
| `note` | VARCHAR | 899 distinct values |
| `nrserv_ucase` | VARCHAR | 19,494 distinct values |
| `denumpropr_ucase` | VARCHAR | 1,635 distinct values |
| `description` | VARCHAR | 36,672 distinct values |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`starea`, 5 distinct values, most common first:

| Value | Rows |
|---|---|
| `Не обследован` | 20,554 |
| `Сохранен` | 13,965 |
| `Не найден` | 1,328 |
| `Утрачен` | 762 |
| `Сохранен. Только нижний центр` | 64 |

`codclasniv`, 24 distinct values, most common first:

| Value | Rows |
|---|---|
| `4` | 11,569 |
| `10` | 9,508 |
| `14` | 6,780 |
| `7` | 2,138 |
| `3` | 2,017 |
| `9` | 1,373 |
| `13` | 961 |
| `1` | 638 |

`hemet`, 3 distinct values, most common first:

| Value | Rows |
|---|---|
| `3` | 12,861 |
| `2` | 12,090 |
| `1` | 11,722 |

`username`, 5 distinct values, most common first:

| Value | Rows |
|---|---|
| `IMONIN` | 22,173 |
| `COTOROBAI` | 8,889 |
| `CASTORNAIA` | 3,805 |
| `None` | 1,518 |
| `ADORIN` | 279 |
| `MARCOVA` | 9 |

## Data quality & usage notes

- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- `codclasne9` carry codes the source never defines. They are preserved verbatim
  rather than decoded, because a guessed code list is worse than none.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('rgn_pgtgeo_old/rgn_pgtgeo_old.parquet');
```

Distribution of `starea`:

```sql
SELECT "starea", count(*) AS n
FROM read_parquet('rgn_pgtgeo_old/rgn_pgtgeo_old.parquet')
GROUP BY 1 ORDER BY n DESC;
```

Rows carrying geometry. Some layers hold null geometries, so filter before a
spatial predicate:

```sql
INSTALL spatial; LOAD spatial;

SELECT count(*)
FROM read_parquet('rgn_pgtgeo_old/rgn_pgtgeo_old.parquet')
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
FROM read_parquet('rgn_pgtgeo_old/rgn_pgtgeo_old.parquet')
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
FROM read_parquet('rgn_pgtgeo_old/rgn_pgtgeo_old.parquet') x
JOIN units u
  ON x.bbox.xmin BETWEEN u.x0 AND u.x1
 AND x.bbox.ymin BETWEEN u.y0 AND u.y1
 AND ST_Within(ST_Centroid(x.geometry), u.geometry)
GROUP BY u.name
ORDER BY n DESC;
```

The catalog's own [AGENTS.md](../AGENTS.md) covers the join keys and the quirks
that apply across every collection here.
