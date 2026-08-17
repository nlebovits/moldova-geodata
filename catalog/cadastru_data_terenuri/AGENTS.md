# AGENTS.md — Terenuri (parcele cadastrale)

Moldova's cadastral parcels: **5,206,686 polygons**, the whole national parcel
fabric. This is the largest and most consequential collection in the catalog.

Every figure here was measured against this file, and every query was run
before it was written.

## Ce este / Что это / What this is

**RO.** Terenuri (parcele cadastrale). Conține 5 206 686 poligoane extrase din
spațiul de lucru `cadastru_data` al serverului geodata.gov.md prin WFS 2.0.0
la data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99
/ Moldova TM (EPSG:4026). Fiind proiectate în metri, `ST_Area` întoarce metri
pătrați, iar un predicat spațial scris pentru un dreptunghi WGS84 nu va găsi
nimic și nu va semnala nicio eroare. Secțiunile de mai jos — interogări,
schemă, note — sunt în engleză.

**RU.** Земельные участки (кадастровые парцеллы). Содержит 5 206 686
полигонов, извлечённых из рабочего пространства `cadastru_data` сервера
geodata.gov.md через WFS 2.0.0 от 2026-08-16. Координаты сохранены в исходной
системе MOLDREF99 / Moldova TM (EPSG:4026). Поскольку координаты проекционные
и заданы в метрах, `ST_Area` возвращает квадратные метры, а пространственный
предикат, записанный для прямоугольника в WGS84, не найдёт ничего и не выдаст
ошибки. Разделы ниже — запросы, схема, примечания — на английском языке.

**EN.** Land parcels (cadastral parcels). Holds 5 206 686 polygons extracted
from the `cadastru_data` workspace of geodata.gov.md over WFS 2.0.0 on
2026-08-16. Coordinates are kept in the source system, MOLDREF99 / Moldova TM
(EPSG:4026). Being projected in metres, `ST_Area` returns square metres, and a
spatial predicate written against a WGS84 envelope will match nothing without
raising an error. The sections below — queries, schema, notes — are in
English.

## Overview

Extracted from `cadastru_data:terenuri` on the geodata.gov.md GeoServer on
2026-08-16 and reconciled exactly against the server's own count.

That reconciliation was not free, and the method is worth knowing because it
shapes what you can trust. The layer cannot be paged off this server: deep
`startIndex` values are not rejected, they simply slow down until a request
exceeds the gateway timeout. It was fetched instead as 199 bounding-box tiles
over the 35 second-level administrative units, plus grid cells covering the
gaps between those boxes, plus four strips catching 131 parcels lying outside
every raion extent. The tiles overlap, so 11,036,391 raw rows deduplicate on
`id` to 5,206,686 — the server's number, to the row.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**: projected, metric,
unreprojected. `ST_Area` returns square metres with no conversion. A predicate
written against a WGS84 envelope matches nothing and raises nothing.

## Accessing the data

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT id, landuse, aria, ST_Area(geometry) AS area_m2
FROM read_parquet(
  'https://data.source.coop/nlebovits/moldova-geodata/'
  || 'cadastru_data_terenuri/cadastru_data_terenuri.parquet')
LIMIT 10;
```

547 MB. Filter or project columns before pulling it whole.

## Schema & field notes

| Column | Type | Notes |
|---|---|---|
| `id` | VARCHAR | The WFS feature id. Unique across all 5,206,686 rows, and the key the tiled fetch deduplicated on |
| `codcadastral` | VARCHAR | Cadastral code, e.g. `92592070093`. **5,199,027 distinct across 5,206,686 rows**, so 7,659 codes repeat and this is not a primary key |
| `cod_parcel` | VARCHAR | Parcel number within its cadastral sector, e.g. `0093`, space-padded |
| `landuse` | VARCHAR | Land use in Romanian prose, not a code. See the distribution below |
| `typeproperty` | VARCHAR | `NEDETERMINAT` on 4,987,330 rows and `PUBLICA` on 219,356. Undetermined on 96% of parcels, so it discriminates far less than its name suggests |
| `aria` | VARCHAR | Area as **text with units**, e.g. `0.14 ha`. Never null. Not a number |
| `description` | VARCHAR | Populated on 5,206,531 rows |
| `OGC_FID` | BIGINT | Row number from the fetch. Carries no meaning; do not join on it |
| `geometry` | GEOMETRY(EPSG:4026) | Polygons in metres. **Zero null geometries** |

### Land use, measured

| Value | Parcels |
|---|---|
| Teren pentru obținerea producției agricole | 2,215,551 |
| Pentru construcţii | 973,928 |
| Nu este indicat | 800,924 |
| Teren pentru grădini | 773,780 |
| NEDETERMINAT | 279,650 |
| Teren pentru cultivarea loturilor pomicole din cadrul întovărășirilor pomicole | 68,066 |

Note that `Nu este indicat` ("not indicated") and `NEDETERMINAT`
("undetermined") are distinct values meaning much the same thing, and together
cover 1,080,574 parcels. Roughly one parcel in five has no usable land-use
classification. The source does not explain the difference and neither does
this catalog.

## Data quality & usage notes

- **`aria` is text, not a number.** `0.14 ha` will not compare or sum. Use
  `ST_Area(geometry)` for metres, which agrees with `aria` on inspection:
  `0.14 ha` against a computed 1,377 m², `0.84 ha` against 8,403 m².
- **Parcel areas span an implausible range.** The median is 1,827 m², the
  minimum is 0 m², and the maximum is 27,446,669 m², which is 27.4 km² in a
  single parcel. Zero-area and extreme parcels are in the source and are
  carried through unaltered. Filter on `ST_Area(geometry)` before any
  statistic that a degenerate polygon would distort.
- **`codcadastral` is not unique.** 7,659 rows share a code with another row.
  Join on `id` instead.
- The extraction is a point-in-time copy. The upstream cadastre changes daily,
  and the catalog records its sync date rather than tracking it.

## Example queries

Parcels and total area by land use:

```sql
INSTALL spatial; LOAD spatial;

SELECT landuse,
       count(*) AS parcels,
       round(sum(ST_Area(geometry)) / 1e6, 1) AS km2
FROM read_parquet('cadastru_data_terenuri/cadastru_data_terenuri.parquet')
GROUP BY landuse
ORDER BY parcels DESC;
```

Drop the degenerate polygons before computing a distribution:

```sql
SELECT round(median(ST_Area(geometry))) AS median_m2,
       count(*) AS parcels
FROM read_parquet('cadastru_data_terenuri/cadastru_data_terenuri.parquet')
WHERE ST_Area(geometry) > 1;
```

## Related collections

`cadastru_data_uat2` holds the 35 raions and municipalities. Both sides are
EPSG:4026, so a spatial join needs no transform:

```sql
INSTALL spatial; LOAD spatial;

SELECT u.name,
       count(*) AS parcels,
       round(sum(ST_Area(p.geometry)) / 1e6, 1) AS km2
FROM read_parquet('cadastru_data_terenuri/cadastru_data_terenuri.parquet') p
JOIN read_parquet('cadastru_data_uat2/cadastru_data_uat2.parquet') u
  ON ST_Within(ST_Centroid(p.geometry), u.geometry)
GROUP BY u.name
ORDER BY parcels DESC;
```

Centroid containment rather than `ST_Intersects` assigns each parcel to exactly
one raion, so the counts sum to the total instead of double-counting parcels on
a boundary.

`cadastru_data_cladiri` holds 1,838,203 buildings and `cadastru_data_adresa_point`
855,851 addresses. Neither carries a documented foreign key to a parcel, so
join them spatially and treat the result as an inference rather than a fact the
source asserts.

The catalog's [AGENTS.md](../AGENTS.md) covers what applies across every
collection here.
