# AGENTS.md — Inundații cu probabilitatea de 0,1%

Generated from this collection's own data. Every number below was measured at
generation time and every query was executed before it shipped.

## Ce este / Что это / What this is

**RO.** Inundații cu probabilitatea de 0,1%. Conține 19 poligoane extrase din
spațiul de lucru `risk` al serverului geodata.gov.md prin WFS 2.0.0 la data de
2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99 / Moldova
TM (EPSG:4026). Fiind proiectate în metri, `ST_Area` întoarce metri pătrați,
iar un predicat spațial scris pentru un dreptunghi WGS84 nu va găsi nimic și
nu va semnala nicio eroare. Secțiunile de mai jos — interogări, schemă, note —
sunt în engleză.

**RU.** Затопление с вероятностью 0,1%. Содержит 19 полигонов, извлечённых из
рабочего пространства `risk` сервера geodata.gov.md через WFS 2.0.0 от
2026-08-16. Координаты сохранены в исходной системе MOLDREF99 / Moldova TM
(EPSG:4026). Поскольку координаты проекционные и заданы в метрах, `ST_Area`
возвращает квадратные метры, а пространственный предикат, записанный для
прямоугольника в WGS84, не найдёт ничего и не выдаст ошибки. Разделы ниже —
запросы, схема, примечания — на английском языке.

**EN.** Flooding, 0.1% annual probability. Holds 19 polygons extracted from
the `risk` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16.
Coordinates are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).
Being projected in metres, `ST_Area` returns square metres, and a spatial
predicate written against a WGS84 envelope will match nothing without raising
an error. The sections below — queries, schema, notes — are in English.

## Overview

`19` features extracted from `risk:All_rivers_wd_RP1000` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**: projected, in metres, and
the source's own system. They are not reprojected. `ST_Area` returns square metres
directly, and a spatial predicate written against a WGS84 envelope will match
nothing without raising an error.

## Accessing the data

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/risk_all_rivers_wd_rp1000/risk_all_rivers_wd_rp1000.parquet')
LIMIT 10;
```

## Schema & field notes

| Column | Type | Notes |
|---|---|---|
| `objectid` | BIGINT | 19 distinct values |
| `river` | VARCHAR | 19 distinct values |
| `shape_length` | DOUBLE | 19 distinct values |
| `shape_area` | DOUBLE | 19 distinct values |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`objectid`, 19 distinct values, most common first:

| Value | Rows |
|---|---|
| `1` | 1 |
| `2` | 1 |
| `3` | 1 |
| `4` | 1 |
| `5` | 1 |
| `6` | 1 |
| `7` | 1 |
| `8` | 1 |

`river`, 19 distinct values, most common first:

| Value | Rows |
|---|---|
| `Lea_Balea` | 1 |
| `Ciuhur` | 1 |
| `Narnova` | 1 |
| `Prut` | 1 |
| `Bic` | 1 |
| `Larga` | 1 |
| `Lapusna` | 1 |
| `SmallTribs` | 1 |

`shape_length`, 19 distinct values, most common first:

| Value | Rows |
|---|---|
| `237053.55975180026` | 1 |
| `92147.34956025645` | 1 |
| `120596.21308455068` | 1 |
| `1594498.380818075` | 1 |
| `217886.96442058068` | 1 |
| `2829319.7592563755` | 1 |
| `204415.35924387007` | 1 |
| `571582.5563926047` | 1 |

`shape_area`, 19 distinct values, most common first:

| Value | Rows |
|---|---|
| `6440052.083904634` | 1 |
| `15249886.468299493` | 1 |
| `75569245.54844055` | 1 |
| `303932524.59438676` | 1 |
| `8700267.486185351` | 1 |
| `6278334.503706571` | 1 |
| `18922827.50599332` | 1 |
| `126495020.013056` | 1 |

## Data quality & usage notes

- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('risk_all_rivers_wd_rp1000/risk_all_rivers_wd_rp1000.parquet');
```

Distribution of `objectid`:

```sql
SELECT "objectid", count(*) AS n
FROM read_parquet('risk_all_rivers_wd_rp1000/risk_all_rivers_wd_rp1000.parquet')
GROUP BY 1 ORDER BY n DESC;
```

Rows carrying geometry. Some layers hold null geometries, so filter before a
spatial predicate:

```sql
INSTALL spatial; LOAD spatial;

SELECT count(*)
FROM read_parquet('risk_all_rivers_wd_rp1000/risk_all_rivers_wd_rp1000.parquet')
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
FROM read_parquet('risk_all_rivers_wd_rp1000/risk_all_rivers_wd_rp1000.parquet')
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
FROM read_parquet('risk_all_rivers_wd_rp1000/risk_all_rivers_wd_rp1000.parquet') x
JOIN units u
  ON x.bbox.xmin BETWEEN u.x0 AND u.x1
 AND x.bbox.ymin BETWEEN u.y0 AND u.y1
 AND ST_Within(ST_Centroid(x.geometry), u.geometry)
GROUP BY u.name
ORDER BY n DESC;
```

The catalog's own [AGENTS.md](../AGENTS.md) covers the join keys and the quirks
that apply across every collection here.
