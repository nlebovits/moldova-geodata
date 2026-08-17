# AGENTS.md — Inundatii la ruperea barajelor

Generated from this collection's own data. Every number below was measured at
generation time and every query was executed before it shipped.

## Ce este / Что это / What this is

**RO.** Inundatii la ruperea barajelor. Conține 17 poligoane extrase din
spațiul de lucru `risk` al serverului geodata.gov.md prin WFS 2.0.0 la data de
2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99 / Moldova
TM (EPSG:4026). Fiind proiectate în metri, `ST_Area` întoarce metri pătrați,
iar un predicat spațial scris pentru un dreptunghi WGS84 nu va găsi nimic și
nu va semnala nicio eroare. Secțiunile de mai jos — interogări, schemă, note —
sunt în engleză.

**RU.** Затопление при прорыве плотин. Содержит 17 полигонов, извлечённых из
рабочего пространства `risk` сервера geodata.gov.md через WFS 2.0.0 от
2026-08-16. Координаты сохранены в исходной системе MOLDREF99 / Moldova TM
(EPSG:4026). Поскольку координаты проекционные и заданы в метрах, `ST_Area`
возвращает квадратные метры, а пространственный предикат, записанный для
прямоугольника в WGS84, не найдёт ничего и не выдаст ошибки. Разделы ниже —
запросы, схема, примечания — на английском языке.

**EN.** Dam-break flooding. Holds 17 polygons extracted from the `risk`
workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16. Coordinates are kept
in the source system, MOLDREF99 / Moldova TM (EPSG:4026). Being projected in
metres, `ST_Area` returns square metres, and a spatial predicate written
against a WGS84 envelope will match nothing without raising an error. The
sections below — queries, schema, notes — are in English.

## Overview

`17` features extracted from `risk:All_Rivers_Dam_Breach` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**: projected, in metres, and
the source's own system. They are not reprojected. `ST_Area` returns square metres
directly, and a spatial predicate written against a WGS84 envelope will match
nothing without raising an error.

## Accessing the data

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/risk_all_rivers_dam_breach/risk_all_rivers_dam_breach.parquet')
LIMIT 10;
```

## Schema & field notes

| Column | Type | Notes |
|---|---|---|
| `objectid` | BIGINT | 17 distinct values |
| `river` | VARCHAR | 17 distinct values |
| `shape_length` | DOUBLE | 17 distinct values |
| `shape_area` | DOUBLE | 17 distinct values |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`objectid`, 17 distinct values, most common first:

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

`river`, 17 distinct values, most common first:

| Value | Rows |
|---|---|
| `Bic` | 1 |
| `Calmatui` | 1 |
| `Ialpug` | 1 |
| `Lapusna` | 1 |
| `Cogalnic` | 1 |
| `Raut` | 1 |
| `Ichel` | 1 |
| `Stiubei` | 1 |

`shape_length`, 17 distinct values, most common first:

| Value | Rows |
|---|---|
| `150440.3223547371` | 1 |
| `6688.529345068101` | 1 |
| `49021.065220881486` | 1 |
| `532052.7178013786` | 1 |
| `215273.57777379325` | 1 |
| `786009.4749257121` | 1 |
| `774340.0993573273` | 1 |
| `130831.36507534902` | 1 |

`shape_area`, 17 distinct values, most common first:

| Value | Rows |
|---|---|
| `23926416.11769612` | 1 |
| `1949921.1185010697` | 1 |
| `4923466.330337219` | 1 |
| `94165688.40576853` | 1 |
| `1724395.5822271346` | 1 |
| `439927.80391590897` | 1 |
| `8759614.120287422` | 1 |
| `24414355.450346302` | 1 |

## Data quality & usage notes

- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('risk_all_rivers_dam_breach/risk_all_rivers_dam_breach.parquet');
```

Distribution of `objectid`:

```sql
SELECT "objectid", count(*) AS n
FROM read_parquet('risk_all_rivers_dam_breach/risk_all_rivers_dam_breach.parquet')
GROUP BY 1 ORDER BY n DESC;
```

Rows carrying geometry. Some layers hold null geometries, so filter before a
spatial predicate:

```sql
INSTALL spatial; LOAD spatial;

SELECT count(*)
FROM read_parquet('risk_all_rivers_dam_breach/risk_all_rivers_dam_breach.parquet')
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
FROM read_parquet('risk_all_rivers_dam_breach/risk_all_rivers_dam_breach.parquet')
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
FROM read_parquet('risk_all_rivers_dam_breach/risk_all_rivers_dam_breach.parquet') x
JOIN units u
  ON x.bbox.xmin BETWEEN u.x0 AND u.x1
 AND x.bbox.ymin BETWEEN u.y0 AND u.y1
 AND ST_Within(ST_Centroid(x.geometry), u.geometry)
GROUP BY u.name
ORDER BY n DESC;
```

The catalog's own [AGENTS.md](../AGENTS.md) covers the join keys and the quirks
that apply across every collection here.
