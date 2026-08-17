# AGENTS.md — Primaria Chisinau Fond Construit

Generated from this collection's own data. Every number below was measured at
generation time and every query was executed before it shipped.

## Ce este / Что это / What this is

**RO.** Fond construit, mun. Chișinău. Conține 630 poligoane extrase din
spațiul de lucru `primaria_chisinau` al serverului geodata.gov.md prin WFS
2.0.0 la data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă
MOLDREF99 / Moldova TM (EPSG:4026). Fiind proiectate în metri, `ST_Area`
întoarce metri pătrați, iar un predicat spațial scris pentru un dreptunghi
WGS84 nu va găsi nimic și nu va semnala nicio eroare. Secțiunile de mai jos —
interogări, schemă, note — sunt în engleză.

**RU.** Застроенный фонд, мун. Кишинёв. Содержит 630 полигонов, извлечённых из
рабочего пространства `primaria_chisinau` сервера geodata.gov.md через WFS
2.0.0 от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 /
Moldova TM (EPSG:4026). Поскольку координаты проекционные и заданы в метрах,
`ST_Area` возвращает квадратные метры, а пространственный предикат, записанный
для прямоугольника в WGS84, не найдёт ничего и не выдаст ошибки. Разделы ниже
— запросы, схема, примечания — на английском языке.

**EN.** Built fund, Chișinău municipality. Holds 630 polygons extracted from
the `primaria_chisinau` workspace of geodata.gov.md over WFS 2.0.0 on
2026-08-16. Coordinates are kept in the source system, MOLDREF99 / Moldova TM
(EPSG:4026). Being projected in metres, `ST_Area` returns square metres, and a
spatial predicate written against a WGS84 envelope will match nothing without
raising an error. The sections below — queries, schema, notes — are in
English.

## Overview

`630` features extracted from `primaria_chisinau:fond_construit` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**: projected, in metres, and
the source's own system. They are not reprojected. `ST_Area` returns square metres
directly, and a spatial predicate written against a WGS84 envelope will match
nothing without raising an error.

## Accessing the data

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/primaria_chisinau_fond_construit/primaria_chisinau_fond_construit.parquet')
LIMIT 10;
```

## Schema & field notes

| Column | Type | Notes |
|---|---|---|
| `fid` | BIGINT | 630 distinct values |
| `codcadastr` | VARCHAR | 309 distinct values |
| `nr_constru` | DOUBLE | 18 distinct values |
| `aria` | VARCHAR | 213 distinct values |
| `perioada` | VARCHAR | 4 distinct values |
| `nivele_supraterane` | BIGINT | 13 distinct values |
| `nivele_subterane` | BIGINT | 2 distinct values |
| `tip_acoperis` | VARCHAR | 5 distinct values |
| `amplasament_parcela` | VARCHAR | 4 distinct values |
| `functie` | VARCHAR | 12 distinct values |
| `apartenenta_stilistica` | VARCHAR | 8 distinct values |
| `valoare_accent` | VARCHAR | 3 distinct values |
| `calitati_imateriale` | VARCHAR | 3 distinct values |
| `integrare_context` | VARCHAR | 4 distinct values |
| `terenul_monumentului` | VARCHAR | 2 distinct values |
| `sursa` | VARCHAR | 3 distinct values |
| `lastmodifieddatetime` | TIMESTAMP | 82 distinct values |
| `stare_generala` | VARCHAR | 2 distinct values |
| `stare_acoperis` | VARCHAR | 4 distinct values |
| `stare_fatade` | VARCHAR | 4 distinct values |
| `note` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `componenta_artistica` | VARCHAR | 2 distinct values |
| `imprejmuire` | VARCHAR | 2 distinct values |
| `uuid` | VARCHAR | 563 distinct values |
| `zona_urbana` | VARCHAR | A single value throughout: `None` |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`nr_constru`, 18 distinct values, most common first:

| Value | Rows |
|---|---|
| `1.0` | 185 |
| `None` | 167 |
| `2.0` | 101 |
| `3.0` | 67 |
| `4.0` | 36 |
| `5.0` | 22 |
| `6.0` | 13 |
| `7.0` | 9 |

`perioada`, 4 distinct values, most common first:

| Value | Rows |
|---|---|
| `post 91` | 351 |
| `ante 44` | 148 |
| `44-91` | 130 |
| `incert` | 1 |

`nivele_supraterane`, 13 distinct values, most common first:

| Value | Rows |
|---|---|
| `1` | 435 |
| `None` | 89 |
| `2` | 56 |
| `3` | 27 |
| `0` | 8 |
| `5` | 3 |
| `4` | 2 |
| `8` | 2 |

`nivele_subterane`, 2 distinct values, most common first:

| Value | Rows |
|---|---|
| `0` | 515 |
| `None` | 89 |
| `1` | 26 |

## Data quality & usage notes

- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- `note` are empty in every row. The source publishes the columns and no
  values, so treat them as absent rather than as unknown.
- `zona_urbana` carry one value throughout, so they cannot discriminate.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('primaria_chisinau_fond_construit/primaria_chisinau_fond_construit.parquet');
```

Distribution of `nr_constru`:

```sql
SELECT "nr_constru", count(*) AS n
FROM read_parquet('primaria_chisinau_fond_construit/primaria_chisinau_fond_construit.parquet')
GROUP BY 1 ORDER BY n DESC;
```

Rows carrying geometry. Some layers hold null geometries, so filter before a
spatial predicate:

```sql
INSTALL spatial; LOAD spatial;

SELECT count(*)
FROM read_parquet('primaria_chisinau_fond_construit/primaria_chisinau_fond_construit.parquet')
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
FROM read_parquet('primaria_chisinau_fond_construit/primaria_chisinau_fond_construit.parquet')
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
FROM read_parquet('primaria_chisinau_fond_construit/primaria_chisinau_fond_construit.parquet') x
JOIN units u
  ON x.bbox.xmin BETWEEN u.x0 AND u.x1
 AND x.bbox.ymin BETWEEN u.y0 AND u.y1
 AND ST_Within(ST_Centroid(x.geometry), u.geometry)
GROUP BY u.name
ORDER BY n DESC;
```

The catalog's own [AGENTS.md](../AGENTS.md) covers the join keys and the quirks
that apply across every collection here.
