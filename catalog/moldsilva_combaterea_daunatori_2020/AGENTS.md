# AGENTS.md — Combatere daunatorilio pentru 2020 (aerian)

Generated from this collection's own data. Every number below was measured at
generation time and every query was executed before it shipped.

## Ce este / Что это / What this is

**RO.** Combatere daunatorilio pentru 2020 (aerian). Conține 91 poligoane
extrase din spațiul de lucru `moldsilva` al serverului geodata.gov.md prin WFS
2.0.0 la data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă
MOLDREF99 / Moldova TM (EPSG:4026). Fiind proiectate în metri, `ST_Area`
întoarce metri pătrați, iar un predicat spațial scris pentru un dreptunghi
WGS84 nu va găsi nimic și nu va semnala nicio eroare. Secțiunile de mai jos —
interogări, schemă, note — sunt în engleză.

**RU.** Борьба с вредителями, 2020 (с воздуха). Содержит 91 полигонов,
извлечённых из рабочего пространства `moldsilva` сервера geodata.gov.md через
WFS 2.0.0 от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 /
Moldova TM (EPSG:4026). Поскольку координаты проекционные и заданы в метрах,
`ST_Area` возвращает квадратные метры, а пространственный предикат, записанный
для прямоугольника в WGS84, не найдёт ничего и не выдаст ошибки. Разделы ниже
— запросы, схема, примечания — на английском языке.

**EN.** Pest control, 2020 (aerial). Holds 91 polygons extracted from the
`moldsilva` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16.
Coordinates are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).
Being projected in metres, `ST_Area` returns square metres, and a spatial
predicate written against a WGS84 envelope will match nothing without raising
an error. The sections below — queries, schema, notes — are in English.

## Overview

`91` features extracted from `moldsilva:combaterea_daunatori_2020` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**: projected, in metres, and
the source's own system. They are not reprojected. `ST_Area` returns square metres
directly, and a spatial predicate written against a WGS84 envelope will match
nothing without raising an error.

## Accessing the data

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/moldsilva_combaterea_daunatori_2020/moldsilva_combaterea_daunatori_2020.parquet')
LIMIT 10;
```

## Schema & field notes

| Column | Type | Notes |
|---|---|---|
| `ocolul_silvic` | VARCHAR | 4 distinct values |
| `parcela` | BIGINT | 53 distinct values |
| `suprafata` | VARCHAR | 91 distinct values |
| `amenintare` | BIGINT | 8 distinct values |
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

## Data quality & usage notes

- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('moldsilva_combaterea_daunatori_2020/moldsilva_combaterea_daunatori_2020.parquet');
```

Distribution of `ocolul_silvic`:

```sql
SELECT "ocolul_silvic", count(*) AS n
FROM read_parquet('moldsilva_combaterea_daunatori_2020/moldsilva_combaterea_daunatori_2020.parquet')
GROUP BY 1 ORDER BY n DESC;
```

Rows carrying geometry. Some layers hold null geometries, so filter before a
spatial predicate:

```sql
INSTALL spatial; LOAD spatial;

SELECT count(*)
FROM read_parquet('moldsilva_combaterea_daunatori_2020/moldsilva_combaterea_daunatori_2020.parquet')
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
FROM read_parquet('moldsilva_combaterea_daunatori_2020/moldsilva_combaterea_daunatori_2020.parquet')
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
FROM read_parquet('moldsilva_combaterea_daunatori_2020/moldsilva_combaterea_daunatori_2020.parquet') x
JOIN units u
  ON x.bbox.xmin BETWEEN u.x0 AND u.x1
 AND x.bbox.ymin BETWEEN u.y0 AND u.y1
 AND ST_Within(ST_Centroid(x.geometry), u.geometry)
GROUP BY u.name
ORDER BY n DESC;
```

The catalog's own [AGENTS.md](../AGENTS.md) covers the join keys and the quirks
that apply across every collection here.
