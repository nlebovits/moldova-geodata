# AGENTS.md — Cladiri (constructii)

Moldova's cadastral buildings: **1,838,203 polygons**, verified against the
server's own count. Every figure below was measured against this file.

## Ce este / Что это / What this is

**RO.** Cladiri (constructii). Conține 1 838 203 poligoane extrase din spațiul
de lucru `cadastru_data` al serverului geodata.gov.md prin WFS 2.0.0 la data
de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99 /
Moldova TM (EPSG:4026). Fiind proiectate în metri, `ST_Area` întoarce metri
pătrați, iar un predicat spațial scris pentru un dreptunghi WGS84 nu va găsi
nimic și nu va semnala nicio eroare. Secțiunile de mai jos — interogări,
schemă, note — sunt în engleză.

**RU.** Здания (сооружения). Содержит 1 838 203 полигонов, извлечённых из
рабочего пространства `cadastru_data` сервера geodata.gov.md через WFS 2.0.0
от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 / Moldova TM
(EPSG:4026). Поскольку координаты проекционные и заданы в метрах, `ST_Area`
возвращает квадратные метры, а пространственный предикат, записанный для
прямоугольника в WGS84, не найдёт ничего и не выдаст ошибки. Разделы ниже —
запросы, схема, примечания — на английском языке.

**EN.** Buildings (structures). Holds 1 838 203 polygons extracted from the
`cadastru_data` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16.
Coordinates are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).
Being projected in metres, `ST_Area` returns square metres, and a spatial
predicate written against a WGS84 envelope will match nothing without raising
an error. The sections below — queries, schema, notes — are in English.

## Overview

Extracted from `cadastru_data:cladiri` over WFS 2.0.0 on 2026-08-16.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**: projected, metric,
unreprojected. `ST_Area` returns square metres directly. A predicate against a
WGS84 envelope matches nothing and raises nothing.

## Accessing the data

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT codcadastral, aria, ST_Area(geometry) AS footprint_m2
FROM read_parquet(
  'https://data.source.coop/nlebovits/moldova-geodata/'
  || 'cadastru_data_cladiri/cadastru_data_cladiri.parquet')
LIMIT 10;
```

## Schema & field notes

| Column | Type | Notes |
|---|---|---|
| `codcadastral` | VARCHAR | Cadastral code of the parcel the building sits on. **1,828,765 distinct across 1,838,203 rows** and null on 4,214, so neither unique nor complete |
| `nr_constructiei` | VARCHAR | Building number within its parcel. 100 distinct values, null on the same 4,214 rows |
| `aria` | VARCHAR | Area as **text with units**, e.g. `19461 m2`. Not a number, and note the unit differs from the parcel layer, which uses hectares |
| `geometry` | GEOMETRY(EPSG:4026) | Building footprint polygons in metres |
| `bbox` | STRUCT | Bounding box written by the extractor for spatial pruning |

There is no stable per-building identifier. `codcadastral` plus
`nr_constructiei` together come closest to one, and 4,214 rows have neither.

## Data quality & usage notes

- **Footprints span an implausible range.** The median is 61 m², which is a
  reasonable house, but the maximum is 2,385,222 m² — a single building of
  2.4 km². 4,998 buildings exceed 10,000 m². Some are genuine industrial or
  agricultural structures and some are certainly errors; the source does not
  distinguish them and neither does this catalog. Filter before any statistic.
- **`aria` is text.** `19461 m2` will not sum or compare. Use
  `ST_Area(geometry)`.
- **Units are inconsistent across the cadastre.** Buildings are labelled in
  m², parcels in ha, administrative units in ha. A pipeline that parses `aria`
  generically across collections will produce numbers wrong by four orders of
  magnitude.
- 4,214 buildings carry no cadastral code at all, so they cannot be tied to a
  parcel by attribute. They still carry geometry.

## Example queries

Footprint distribution, excluding the extreme tail:

```sql
INSTALL spatial; LOAD spatial;

SELECT round(median(ST_Area(geometry))) AS median_m2,
       count(*) AS buildings
FROM read_parquet('cadastru_data_cladiri/cadastru_data_cladiri.parquet')
WHERE ST_Area(geometry) BETWEEN 1 AND 10000;
```

Buildings per raion, joined spatially in the native CRS:

```sql
INSTALL spatial; LOAD spatial;

SELECT u.name, count(*) AS buildings
FROM read_parquet('cadastru_data_cladiri/cadastru_data_cladiri.parquet') b
JOIN read_parquet('cadastru_data_uat2/cadastru_data_uat2.parquet') u
  ON ST_Within(ST_Centroid(b.geometry), u.geometry)
GROUP BY u.name
ORDER BY buildings DESC;
```

## Related collections

`cadastru_data_terenuri` holds the 5,206,686 parcels these buildings sit on.
Both carry `codcadastral`, which is tempting as a join key and is not one: it
repeats in both collections and is null on some rows in each. Joining
spatially and treating the result as an inference is more honest than joining
on a code the source never documents as a key.

```sql
-- Buildings to their parcel, spatially rather than by code
INSTALL spatial; LOAD spatial;

SELECT b.codcadastral AS building_code,
       p.id AS parcel_id,
       p.landuse
FROM read_parquet('cadastru_data_cladiri/cadastru_data_cladiri.parquet') b
JOIN read_parquet('cadastru_data_terenuri/cadastru_data_terenuri.parquet') p
  ON ST_Within(ST_Centroid(b.geometry), p.geometry)
LIMIT 100;
```

`cadastru_data_adresa_point` holds 855,851 addresses, roughly one for every
two buildings.

The catalog's [AGENTS.md](../AGENTS.md) covers what applies everywhere here.
