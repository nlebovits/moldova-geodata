# AGENTS.md — Inundații cu probabilitatea de 1%

Modelled flood extent for a 1% annual exceedance probability — the hundred-year
flood — across **19 river systems**, covering 2,443.5 km².

## Ce este / Что это / What this is

**RO.** Inundații cu probabilitatea de 1%. Conține 19 poligoane extrase din
spațiul de lucru `risk` al serverului geodata.gov.md prin WFS 2.0.0 la data de
2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99 / Moldova
TM (EPSG:4026). Fiind proiectate în metri, `ST_Area` întoarce metri pătrați,
iar un predicat spațial scris pentru un dreptunghi WGS84 nu va găsi nimic și
nu va semnala nicio eroare. Secțiunile de mai jos — interogări, schemă, note —
sunt în engleză.

**RU.** Затопление с вероятностью 1%. Содержит 19 полигонов, извлечённых из
рабочего пространства `risk` сервера geodata.gov.md через WFS 2.0.0 от
2026-08-16. Координаты сохранены в исходной системе MOLDREF99 / Moldova TM
(EPSG:4026). Поскольку координаты проекционные и заданы в метрах, `ST_Area`
возвращает квадратные метры, а пространственный предикат, записанный для
прямоугольника в WGS84, не найдёт ничего и не выдаст ошибки. Разделы ниже —
запросы, схема, примечания — на английском языке.

**EN.** Flooding, 1% annual probability. Holds 19 polygons extracted from the
`risk` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16. Coordinates
are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026). Being
projected in metres, `ST_Area` returns square metres, and a spatial predicate
written against a WGS84 envelope will match nothing without raising an error.
The sections below — queries, schema, notes — are in English.

## Overview

Extracted from `risk:All_rivers_wd_RP0100` over WFS 2.0.0 on 2026-08-16,
matching the server's own count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**: projected, metric,
unreprojected. `ST_Area` returns square metres directly.

**These are modelled surfaces, not observations.** They come from flood
modelling under the Apele Moldovei programme. The source publishes no model
version, no input data, no date of production, and no accuracy statement, so
this catalog can tell you what the polygons say and nothing about how far to
trust them. Treat them as indicative rather than regulatory.

## Accessing the data

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT river, ST_Area(geometry) / 1e6 AS km2
FROM read_parquet(
  'https://data.source.coop/nlebovits/moldova-geodata/'
  || 'risk_all_rivers_wd_rp0100/risk_all_rivers_wd_rp0100.parquet')
ORDER BY km2 DESC;
```

## Schema & field notes

| Column | Type | Notes |
|---|---|---|
| `objectid` | BIGINT | Unique across all 19 rows |
| `river` | VARCHAR | River system name, one polygon each: Prut, Larga, Tigheci, Calmatui, Lapusna, Lea_Balea and 13 more |
| `shape_length` | DOUBLE | Perimeter as stored by the source. Agrees with `ST_Perimeter` |
| `shape_area` | DOUBLE | Area as stored by the source. Agrees with `ST_Area`, and unlike the cadastre's `aria`, this one is a number |
| `geometry` | GEOMETRY(EPSG:4026) | One multipolygon per river system |
| `bbox` | STRUCT | Bounding box for spatial pruning |

Note `Lea_Balea`, which carries an underscore where the other names do not.
That is the source's spelling and is preserved.

## Data quality & usage notes

- **Nineteen rows, one per river system.** Each polygon is the whole modelled
  extent for that system, so a query about a place needs a spatial predicate
  rather than a name.
- The three return periods are separate collections rather than one collection
  with a period column. Comparing them means reading all three.
- No model provenance is published. See the catalog's known-issues page.

## Example queries

Flood extent by river:

```sql
INSTALL spatial; LOAD spatial;

SELECT river, round(ST_Area(geometry) / 1e6, 1) AS km2
FROM read_parquet('risk_all_rivers_wd_rp0100/risk_all_rivers_wd_rp0100.parquet')
ORDER BY km2 DESC;
```

Buildings inside the 1% flood extent, which is the question this collection
exists to answer:

```sql
INSTALL spatial; LOAD spatial;

SELECT f.river, count(*) AS buildings
FROM read_parquet('cadastru_data_cladiri/cadastru_data_cladiri.parquet') b
JOIN read_parquet('risk_all_rivers_wd_rp0100/risk_all_rivers_wd_rp0100.parquet') f
  ON ST_Within(ST_Centroid(b.geometry), f.geometry)
GROUP BY f.river
ORDER BY buildings DESC;
```

Both sides are EPSG:4026, so no transform is needed, but budget for it: the
flood polygons are complex, and 5,000 points take about 8 seconds to test,
which puts 1.8M buildings near an hour.

Prefilter on the bounding box first. `ST_Within` against the real polygon is
the expensive part, and the `bbox` column discards most candidates before it
runs:

```sql
INSTALL spatial; LOAD spatial;

WITH extent AS (
  SELECT river, geometry,
         ST_XMin(geometry) x0, ST_YMin(geometry) y0,
         ST_XMax(geometry) x1, ST_YMax(geometry) y1
  FROM read_parquet('risk_all_rivers_wd_rp0100/risk_all_rivers_wd_rp0100.parquet')
)
SELECT e.river, count(*) AS buildings
FROM read_parquet('cadastru_data_cladiri/cadastru_data_cladiri.parquet') b
JOIN extent e
  ON b.bbox.xmin BETWEEN e.x0 AND e.x1
 AND b.bbox.ymin BETWEEN e.y0 AND e.y1
 AND ST_Within(ST_Centroid(b.geometry), e.geometry)
GROUP BY e.river
ORDER BY buildings DESC;
```

## Related collections

`risk_all_rivers_wd_rp0200` is the 0.5% probability extent and
`risk_all_rivers_wd_rp1000` the 0.1%. Rarer floods cover more ground, so the
three nest: anything inside the 1% extent is inside the other two.

`risk_all_rivers_dam_breach` models dam failure rather than rainfall, and is
not comparable to the return-period surfaces.

The catalog's [AGENTS.md](../AGENTS.md) covers the rest.
