# AGENTS.md — Adrese (punct de referinta)

## Despre date / О данных / About the data

**RO.** Adrese (punct de referinta). Conține 855 851 puncte extrase din
spațiul de lucru `cadastru_data` al serverului geodata.gov.md prin WFS 2.0.0
la data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99
/ Moldova TM (EPSG:4026).

**RU.** Адреса (опорная точка). Содержит 855 851 точек, извлечённых из
рабочего пространства `cadastru_data` сервера geodata.gov.md через WFS 2.0.0
от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 / Moldova TM
(EPSG:4026).

**EN.** Addresses (reference point). Holds 855 851 points extracted from the
`cadastru_data` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16.
Coordinates are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

Extracted from `cadastru_data:adresa_point` over WFS 2.0.0 on 2026-08-16.
Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, projected and metric.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT gfullname, nrcasa
FROM read_parquet(
  'https://data.source.coop/nlebovits/moldova-geodata/'
  || 'cadastru/adresa_point/cadastru_data_adresa_point.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `gfullname` | VARCHAR | The full address, comma-separated from raion down to house number. **855,849 distinct across 855,851 rows**, so effectively unique |
| `gfullname_up` | VARCHAR | The same string uppercased. 855,833 distinct, so 16 addresses collide once case is discarded |
| `nrcasa` | VARCHAR | House number on its own, 4,975 distinct values. Text, not a number: it carries letters and suffixes |
| `geometry` | GEOMETRY(EPSG:4026) | A single reference point per address, in metres |
| `bbox` | STRUCT | Bounding box written by the extractor |

### The address string is structured

`gfullname` follows a consistent comma-separated hierarchy:

```
r-nul Cahul, sat. Slobozia Mare, str. Petru Rareș 6
raion       , locality         , street and number
```

The prefixes are Romanian abbreviations: `r-nul` for raion, `mun.` for
municipality, `sat.` for village, `or.` for town, `str.` for street. The
source does not publish this as a schema — it is a pattern observed across the
data, so parse defensively and expect exceptions.

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 855,851 `POINT`.
- Extent (EPSG:4026): x 72,738 to 332,309 m, y 37,213 to 372,064 m (259.6 × 334.9 km).
<!-- geometry:end -->

## Data quality

- **There is no separate street or locality column.** Splitting `gfullname` is
  the only way to get its parts, and it is a text convention rather than a
  documented format.
- **`nrcasa` is text.** Sorting it lexically puts `10` before `2`. It also
  duplicates the number already at the end of `gfullname`.
- **No link to a building or parcel.** The collection carries no
  `codcadastral` and no building reference, so tying an address to a structure
  means a spatial join and an inference.
- One address point does not mean one building. 855,851 addresses sit against
  1,838,203 buildings.

## Example queries

Addresses per raion, parsed from the address string:

```sql
SELECT split_part(gfullname, ',', 1) AS raion,
       count(*) AS addresses
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/cadastru/adresa_point/cadastru_data_adresa_point.parquet')
GROUP BY raion
ORDER BY addresses DESC;
```

Find addresses on a named street:

```sql
SELECT gfullname
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/cadastru/adresa_point/cadastru_data_adresa_point.parquet')
WHERE gfullname ILIKE '%Petru Rareș%'
LIMIT 20;
```

Attach each address to the building containing it:

```sql
INSTALL spatial; LOAD spatial;

SELECT a.gfullname, ST_Area(b.geometry) AS footprint_m2
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/cadastru/adresa_point/cadastru_data_adresa_point.parquet') a
JOIN read_parquet('https://data.source.coop/nlebovits/moldova-geodata/cadastru/cladiri/cadastru_data_cladiri.parquet') b
  ON ST_Within(a.geometry, b.geometry)
LIMIT 100;
```

An address point outside every footprint is common: the point is a reference
location rather than a guaranteed interior point, so treat a miss as normal
rather than as an error.

## Related collections

`cadastru/strazi_rm` holds 35,104 street segments and
`cadastru/uat1` the 895 localities, both of which the address string
names in text. Joining them to this collection means matching strings or
geometry, since the source publishes no keys.

The catalog's [AGENTS.md](../../AGENTS.md) covers the rest.
