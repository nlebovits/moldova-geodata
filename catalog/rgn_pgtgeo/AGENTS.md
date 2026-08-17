# AGENTS.md — Rgn Pgtgeo

Generated from this collection's own data. Every number below was measured at
generation time and every query was executed before it shipped.

## Ce este / Что это / What this is

**RO.** pgtgeo. Conține 45 259 puncte extrase din spațiul de lucru `rgn` al
serverului geodata.gov.md prin WFS 2.0.0 la data de 2026-08-16. Coordonatele
sunt păstrate în sistemul sursă MOLDREF99 / Moldova TM (EPSG:4026). Fiind
proiectate în metri, `ST_Area` întoarce metri pătrați, iar un predicat spațial
scris pentru un dreptunghi WGS84 nu va găsi nimic și nu va semnala nicio
eroare. Secțiunile de mai jos — interogări, schemă, note — sunt în engleză.

**RU.** pgtgeo. Содержит 45 259 точек, извлечённых из рабочего пространства
`rgn` сервера geodata.gov.md через WFS 2.0.0 от 2026-08-16. Координаты
сохранены в исходной системе MOLDREF99 / Moldova TM (EPSG:4026). Поскольку
координаты проекционные и заданы в метрах, `ST_Area` возвращает квадратные
метры, а пространственный предикат, записанный для прямоугольника в WGS84, не
найдёт ничего и не выдаст ошибки. Разделы ниже — запросы, схема, примечания —
на английском языке.

**EN.** pgtgeo. Holds 45 259 points extracted from the `rgn` workspace of
geodata.gov.md over WFS 2.0.0 on 2026-08-16. Coordinates are kept in the
source system, MOLDREF99 / Moldova TM (EPSG:4026). Being projected in metres,
`ST_Area` returns square metres, and a spatial predicate written against a
WGS84 envelope will match nothing without raising an error. The sections below
— queries, schema, notes — are in English.

## Overview

`45,259` features extracted from `rgn:pgtgeo` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**: projected, in metres, and
the source's own system. They are not reprojected. `ST_Area` returns square metres
directly, and a spatial predicate written against a WGS84 envelope will match
nothing without raising an error.

## Accessing the data

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/rgn_pgtgeo/rgn_pgtgeo.parquet')
LIMIT 10;
```

## Schema & field notes

| Column | Type | Notes |
|---|---|---|
| `idpct` | BIGINT | 39,008 distinct values |
| `nrservtemp` | VARCHAR | 21,081 distinct values |
| `denumproprom` | VARCHAR | 1,689 distinct values |
| `nrmarc` | VARCHAR | 1,426 distinct values |
| `tipcent` | VARCHAR | 165 distinct values |
| `starea` | VARCHAR | 5 distinct values |
| `clasa` | VARCHAR | 43 distinct values |
| `locatia` | VARCHAR | 12,603 distinct values |
| `abris` | VARCHAR | 12,817 distinct values |
| `e` | DOUBLE | 33,097 distinct values |
| `n` | DOUBLE | 33,727 distinct values |
| `hn` | DOUBLE | 31,728 distinct values |
| `codclasnivhn` | BIGINT | 27 distinct values |
| `codlucru` | BIGINT | 10,301 distinct values |
| `n99` | DOUBLE | 36,912 distinct values |
| `e99` | DOUBLE | 36,754 distinct values |
| `he` | DOUBLE | 23,228 distinct values |
| `hemet` | BIGINT | 4 distinct values |
| `codclasne99` | BIGINT | 34 distinct values. **The source publishes no code list**, so the meaning is unknown |
| `registerdate` | TIMESTAMP | 924 distinct values |
| `username` | VARCHAR | 6 distinct values |
| `lastchangedate` | TIMESTAMP | 2,040 distinct values |
| `lastchangeuser` | VARCHAR | 7 distinct values |
| `name` | VARCHAR | 578 distinct values |
| `note` | VARCHAR | 923 distinct values |
| `nrserv_ucase` | VARCHAR | 21,000 distinct values |
| `denumpropr_ucase` | VARCHAR | 1,688 distinct values |
| `description` | VARCHAR | 43,879 distinct values |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`starea`, 5 distinct values, most common first:

| Value | Rows |
|---|---|
| `Necercetat` | 25,415 |
| `Păstrat` | 16,987 |
| `Nedepistat` | 1,796 |
| `Distrus` | 972 |
| `S-a păstrat centrul de jos` | 89 |

`hemet`, 4 distinct values, most common first:

| Value | Rows |
|---|---|
| `2` | 17,242 |
| `1` | 14,402 |
| `3` | 13,594 |
| `4` | 21 |

`username`, 6 distinct values, most common first:

| Value | Rows |
|---|---|
| `IMONIN` | 28,220 |
| `COTOROBAI` | 8,890 |
| `CASTORNAIA` | 3,944 |
| `SYSTEM` | 2,414 |
| `None` | 1,518 |
| `ADORIN` | 264 |
| `MARCOVA` | 9 |

`lastchangeuser`, 7 distinct values, most common first:

| Value | Rows |
|---|---|
| `GEODEZYREG` | 31,555 |
| `AVERBUHS` | 7,944 |
| `None` | 2,347 |
| `SYS` | 1,629 |
| `CASTORNAIA` | 931 |
| `MARCOVA` | 364 |
| `SYSTEM` | 281 |
| `COTOROBAI` | 208 |

## Data quality & usage notes

- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- `codclasne99` carry codes the source never defines. They are preserved verbatim
  rather than decoded, because a guessed code list is worse than none.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('rgn_pgtgeo/rgn_pgtgeo.parquet');
```

Distribution of `starea`:

```sql
SELECT "starea", count(*) AS n
FROM read_parquet('rgn_pgtgeo/rgn_pgtgeo.parquet')
GROUP BY 1 ORDER BY n DESC;
```

Rows carrying geometry. Some layers hold null geometries, so filter before a
spatial predicate:

```sql
INSTALL spatial; LOAD spatial;

SELECT count(*)
FROM read_parquet('rgn_pgtgeo/rgn_pgtgeo.parquet')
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
FROM read_parquet('rgn_pgtgeo/rgn_pgtgeo.parquet')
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
FROM read_parquet('rgn_pgtgeo/rgn_pgtgeo.parquet') x
JOIN units u
  ON x.bbox.xmin BETWEEN u.x0 AND u.x1
 AND x.bbox.ymin BETWEEN u.y0 AND u.y1
 AND ST_Within(ST_Centroid(x.geometry), u.geometry)
GROUP BY u.name
ORDER BY n DESC;
```

The catalog's own [AGENTS.md](../AGENTS.md) covers the join keys and the quirks
that apply across every collection here.
