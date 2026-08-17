# AGENTS.md — Caroiaj Caroiaj Mr99 Retea 500 Lch

Generated from this collection's own data. Every number below was measured at
generation time and every query was executed before it shipped.

## Ce este / Что это / What this is

**RO.** Caroiaj MOLDREF99, rețea 500 m. Conține 13 012 poligoane extrase din
spațiul de lucru `caroiaj` al serverului geodata.gov.md prin WFS 2.0.0 la data
de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99 /
Moldova TM (EPSG:4026). Fiind proiectate în metri, `ST_Area` întoarce metri
pătrați, iar un predicat spațial scris pentru un dreptunghi WGS84 nu va găsi
nimic și nu va semnala nicio eroare. Secțiunile de mai jos — interogări,
schemă, note — sunt în engleză.

**RU.** Координатная сетка MOLDREF99, шаг 500 м. Содержит 13 012 полигонов,
извлечённых из рабочего пространства `caroiaj` сервера geodata.gov.md через
WFS 2.0.0 от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 /
Moldova TM (EPSG:4026). Поскольку координаты проекционные и заданы в метрах,
`ST_Area` возвращает квадратные метры, а пространственный предикат, записанный
для прямоугольника в WGS84, не найдёт ничего и не выдаст ошибки. Разделы ниже
— запросы, схема, примечания — на английском языке.

**EN.** Grid MOLDREF99, 500 m spacing. Holds 13 012 polygons extracted from
the `caroiaj` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16.
Coordinates are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).
Being projected in metres, `ST_Area` returns square metres, and a spatial
predicate written against a WGS84 envelope will match nothing without raising
an error. The sections below — queries, schema, notes — are in English.

## Overview

`13,012` features extracted from `caroiaj:Caroiaj_MR99_Retea_500_LCh` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**: projected, in metres, and
the source's own system. They are not reprojected. `ST_Area` returns square metres
directly, and a spatial predicate written against a WGS84 envelope will match
nothing without raising an error.

## Accessing the data

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/caroiaj_caroiaj_mr99_retea_500_lch/caroiaj_caroiaj_mr99_retea_500_lch.parquet')
LIMIT 10;
```

## Schema & field notes

| Column | Type | Notes |
|---|---|---|
| `fid_` | BIGINT | A single value throughout: `0` |
| `entity` | VARCHAR | A single value throughout: `LWPolyline` |
| `layer` | VARCHAR | 7 distinct values. **The source publishes no code list**, so the meaning is unknown |
| `color` | BIGINT | 7 distinct values |
| `linetype` | VARCHAR | A single value throughout: `Continuous` |
| `elevation` | BIGINT | A single value throughout: `0` |
| `linewt` | BIGINT | A single value throughout: `25` |
| `refname` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `angle` | BIGINT | A single value throughout: `0` |
| `nom` | VARCHAR | 13,003 distinct values |
| `path` | VARCHAR | A single value throughout: `MultiPolygon?crs=EPSG:4026&field=FID_:long(10,0)&field=Entity:string(16,0)&field=Layer:string(254,0)&field=Color:integer(5,0)&field=Linetype:string(254,0)&field=Elevation:double(18,11)&field=LineWt:integer(5,0)&field=RefName:string(254,0)&field=FID__2:lo` |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`layer`, 7 distinct values, most common first:

| Value | Rows |
|---|---|
| `MR99_Retea_500_LCh` | 8,951 |
| `MR99_Retea_500_LCh_NW` | 1,239 |
| `MR99_Retea_500_LCh_N` | 745 |
| `MR99_Retea_500_LCh_VV` | 704 |
| `MR99_Retea_500_LCh_Cr` | 623 |
| `MR99_Retea_500_LCh_Sn` | 416 |
| `MR99_Retea_500_LCh_Bc` | 334 |

`color`, 7 distinct values, most common first:

| Value | Rows |
|---|---|
| `7` | 8,951 |
| `5` | 1,239 |
| `4` | 745 |
| `40` | 704 |
| `3` | 623 |
| `6` | 416 |
| `1` | 334 |

## Data quality & usage notes

- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- `refname` are empty in every row. The source publishes the columns and no
  values, so treat them as absent rather than as unknown.
- `fid_`, `entity`, `linetype`, `elevation`, `linewt`, `angle`, `path` carry one value throughout, so they cannot discriminate.
- `layer` carry codes the source never defines. They are preserved verbatim
  rather than decoded, because a guessed code list is worse than none.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('caroiaj_caroiaj_mr99_retea_500_lch/caroiaj_caroiaj_mr99_retea_500_lch.parquet');
```

Distribution of `layer`:

```sql
SELECT "layer", count(*) AS n
FROM read_parquet('caroiaj_caroiaj_mr99_retea_500_lch/caroiaj_caroiaj_mr99_retea_500_lch.parquet')
GROUP BY 1 ORDER BY n DESC;
```

Rows carrying geometry. Some layers hold null geometries, so filter before a
spatial predicate:

```sql
INSTALL spatial; LOAD spatial;

SELECT count(*)
FROM read_parquet('caroiaj_caroiaj_mr99_retea_500_lch/caroiaj_caroiaj_mr99_retea_500_lch.parquet')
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
FROM read_parquet('caroiaj_caroiaj_mr99_retea_500_lch/caroiaj_caroiaj_mr99_retea_500_lch.parquet')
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
FROM read_parquet('caroiaj_caroiaj_mr99_retea_500_lch/caroiaj_caroiaj_mr99_retea_500_lch.parquet') x
JOIN units u
  ON x.bbox.xmin BETWEEN u.x0 AND u.x1
 AND x.bbox.ymin BETWEEN u.y0 AND u.y1
 AND ST_Within(ST_Centroid(x.geometry), u.geometry)
GROUP BY u.name
ORDER BY n DESC;
```

The catalog's own [AGENTS.md](../AGENTS.md) covers the join keys and the quirks
that apply across every collection here.
