# AGENTS.md — limitele de gestiune entitatilor silvice RM

Generated from this collection's own data. Every number below was measured at
generation time and every query was executed before it shipped.

## Ce este / Что это / What this is

**RO.** Limitele de gestiune ale entităților silvice din RM. Conține 23
poligoane extrase din spațiul de lucru `moldsilva` al serverului
geodata.gov.md prin WFS 2.0.0 la data de 2026-08-16. Coordonatele sunt
păstrate în sistemul sursă MOLDREF99 / Moldova TM (EPSG:4026). Fiind
proiectate în metri, `ST_Area` întoarce metri pătrați, iar un predicat spațial
scris pentru un dreptunghi WGS84 nu va găsi nimic și nu va semnala nicio
eroare. Secțiunile de mai jos — interogări, schemă, note — sunt în engleză.

**RU.** Границы управления лесохозяйственных единиц РМ. Содержит 23 полигонов,
извлечённых из рабочего пространства `moldsilva` сервера geodata.gov.md через
WFS 2.0.0 от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 /
Moldova TM (EPSG:4026). Поскольку координаты проекционные и заданы в метрах,
`ST_Area` возвращает квадратные метры, а пространственный предикат, записанный
для прямоугольника в WGS84, не найдёт ничего и не выдаст ошибки. Разделы ниже
— запросы, схема, примечания — на английском языке.

**EN.** Management boundaries of Moldovan forestry entities. Holds 23 polygons
extracted from the `moldsilva` workspace of geodata.gov.md over WFS 2.0.0 on
2026-08-16. Coordinates are kept in the source system, MOLDREF99 / Moldova TM
(EPSG:4026). Being projected in metres, `ST_Area` returns square metres, and a
spatial predicate written against a WGS84 envelope will match nothing without
raising an error. The sections below — queries, schema, notes — are in
English.

## Overview

`23` features extracted from `moldsilva:limitele_de_gestiune_entitatilor_silvice_RM` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**: projected, in metres, and
the source's own system. They are not reprojected. `ST_Area` returns square metres
directly, and a spatial predicate written against a WGS84 envelope will match
nothing without raising an error.

## Accessing the data

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/moldsilva_limitele_de_gestiune_entitatilor_silvice_rm/moldsilva_limitele_de_gestiune_entitatilor_silvice_rm.parquet')
LIMIT 10;
```

## Schema & field notes

| Column | Type | Notes |
|---|---|---|
| `entitatea` | VARCHAR | 23 distinct values |
| `adresa` | VARCHAR | 23 distinct values |
| `e_mail` | VARCHAR | 23 distinct values |
| `contacte` | VARCHAR | 23 distinct values |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`entitatea`, 23 distinct values, most common first:

| Value | Rows |
|---|---|
| `ÎS Glodeni` | 1 |
| `ÎS Chişinău` | 1 |
| `ÎS Orhei` | 1 |
| `ÎS Hînceşti-Silva` | 1 |
| `RN Pădurea Domneasca` | 1 |
| `ÎS Soroca` | 1 |
| `ÎS Silva-Centru Ungheni` | 1 |
| `ÎS Teleneşti` | 1 |

`adresa`, 23 distinct values, most common first:

| Value | Rows |
|---|---|
| `MD 4601, or. Edineţ, Şoseaua Bucovinei, nr.24` | 1 |
| `MD 4400, or. Călăraşi, str. Bojole, nr. 17` | 1 |
| `UTA Găgăuzia, mun. Comrat, str. Tretiacov, nr.123` | 1 |
| `MD 5320 s. Slobozia Mare, str. Nuferilor 1` | 1 |
| `MD 3400 or Hînceşti , Str. A. Marinescu, 14` | 1 |
| `MD 3721, r-nul Strășeni, com. Lozova` | 1 |
| `MD 3500 or. Orhei, Str. V. Lupu 166` | 1 |
| `MD 3603, or. Ungheni, str.Alexandru Cosmescu, nr.1` | 1 |

`e_mail`, 23 distinct values, most common first:

| Value | Rows |
|---|---|
| `straseni@moldsilva.gov.md
` | 1 |
| `soldanesti@moldsilva.gov.md
` | 1 |
| `comrat@moldsilva.gov.md
` | 1 |
| `codrii@moldsilva.gov.md
` | 1 |
| `sil-razeni@moldsilva.gov.md
` | 1 |
| `plaiulfagului@moldsilva.gov.md
` | 1 |
| `prutuldejos@moldsilva.gov` | 1 |
| `hincesti-silva@moldsilva.gov.md
` | 1 |

`contacte`, 23 distinct values, most common first:

| Value | Rows |
|---|---|
| `0 264 2 38 70` | 1 |
| `0 237 2 56 51` | 1 |
| `0 22 74 69 29` | 1 |
| `0 244 2 05 89` | 1 |
| `0 552 5 97 96` | 1 |
| `0 293 6 01 59` | 1 |
| `0 249 2 49 98` | 1 |
| `0 230 2 61 52` | 1 |

## Data quality & usage notes

- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('moldsilva_limitele_de_gestiune_entitatilor_silvice_rm/moldsilva_limitele_de_gestiune_entitatilor_silvice_rm.parquet');
```

Distribution of `entitatea`:

```sql
SELECT "entitatea", count(*) AS n
FROM read_parquet('moldsilva_limitele_de_gestiune_entitatilor_silvice_rm/moldsilva_limitele_de_gestiune_entitatilor_silvice_rm.parquet')
GROUP BY 1 ORDER BY n DESC;
```

Rows carrying geometry. Some layers hold null geometries, so filter before a
spatial predicate:

```sql
INSTALL spatial; LOAD spatial;

SELECT count(*)
FROM read_parquet('moldsilva_limitele_de_gestiune_entitatilor_silvice_rm/moldsilva_limitele_de_gestiune_entitatilor_silvice_rm.parquet')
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
FROM read_parquet('moldsilva_limitele_de_gestiune_entitatilor_silvice_rm/moldsilva_limitele_de_gestiune_entitatilor_silvice_rm.parquet')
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
FROM read_parquet('moldsilva_limitele_de_gestiune_entitatilor_silvice_rm/moldsilva_limitele_de_gestiune_entitatilor_silvice_rm.parquet') x
JOIN units u
  ON x.bbox.xmin BETWEEN u.x0 AND u.x1
 AND x.bbox.ymin BETWEEN u.y0 AND u.y1
 AND ST_Within(ST_Centroid(x.geometry), u.geometry)
GROUP BY u.name
ORDER BY n DESC;
```

The catalog's own [AGENTS.md](../AGENTS.md) covers the join keys and the quirks
that apply across every collection here.
