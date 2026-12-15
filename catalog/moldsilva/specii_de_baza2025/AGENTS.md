# AGENTS.md — specii_de _baza2025

## Despre date / О данных / About the data

**RO.** Specii de bază, 2025. Conține 89 635 poligoane extrase din spațiul de
lucru `moldsilva` al serverului geodata.gov.md prin WFS 2.0.0 la data de
2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99 / Moldova
TM (EPSG:4026).

**RU.** Основные породы, 2025. Содержит 89 635 полигонов, извлечённых из
рабочего пространства `moldsilva` сервера geodata.gov.md через WFS 2.0.0 от
2026-08-16. Координаты сохранены в исходной системе MOLDREF99 / Moldova TM
(EPSG:4026).

**EN.** Principal tree species, 2025. Holds 89 635 polygons extracted from the
`moldsilva` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16.
Coordinates are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`89,635` features extracted from `moldsilva:specii_de _baza2025` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/moldsilva/specii_de_baza2025/moldsilva_specii_de_baza2025.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `unitatea_a` | VARCHAR | 6,802 distinct values; most frequent `23A`, `24A`, `25A` |
| `suprafata` | DOUBLE | 89,608 distinct values; range 6.76803e-05 to 100.187 |
| `vârsta` | BIGINT | 160 distinct values; range 0 to 205 |
| `consistent` | VARCHAR | 18 distinct values; most frequent `0.8`, `0.7`, `0` |
| `clp` | BIGINT | 6 distinct values; range 0 to 5 |
| `lp` | VARCHAR | 40 distinct values; most frequent `46`, `48`, `47` |
| `specia` | VARCHAR | 60 distinct values; most frequent `SC`, `ST`, `GO` |
| `compozitia` | VARCHAR | 20,546 distinct values; most frequent `0`, `SC10`, `SC9DT1` |
| `inclinarea` | BIGINT | 135 distinct values; range 0 to 225 |
| `sol` | BIGINT | 62 distinct values; range 0 to 9,901 |
| `eroziunea` | VARCHAR | 9 distinct values; most frequent `S1`, `S2`, `S3` |
| `flora` | BIGINT | 25 distinct values; range 0 to 95 |
| `tst` | BIGINT | 46 distinct values; range 0 to 14,840 |
| `tp` | BIGINT | 75 distinct values; range 0 to 12,426 |
| `litiera` | BIGINT | 7 distinct values; range 0 to 6 |
| `proprietat` | VARCHAR | A single value throughout: `Moldsilva` |
| `up` | VARCHAR | 83 distinct values; most frequent `RN Pădurea Domneasca`, `UP Vărzărești`, `UP Talmaza` |
| `data` | VARCHAR | 11 distinct values; most frequent `2015-12-31Z`, `2014-12-31Z`, `2019-12-31Z` |
| `denumirea` | VARCHAR | 57 distinct values; most frequent `Salcâm`, `Stejar pedunculat`, `Gorun` |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`consistent`, 18 distinct values, most common first:

| Value | Rows |
|---|---|
| `0.8` | 25,290 |
| `0.7` | 20,951 |
| `0` | 12,262 |
| `0.9` | 10,867 |
| `0.6` | 7,132 |
| `0.5` | 3,515 |
| `1` | 3,307 |
| `0.4` | 2,014 |

`clp`, 6 distinct values, most common first:

| Value | Rows |
|---|---|
| `5` | 27,083 |
| `3` | 22,736 |
| `4` | 19,536 |
| `0` | 12,262 |
| `2` | 6,260 |
| `None` | 1,316 |
| `1` | 442 |

`eroziunea`, 9 distinct values, most common first:

| Value | Rows |
|---|---|
| `None` | 79,088 |
| `S1` | 5,041 |
| `S2` | 2,811 |
| `S3` | 2,077 |
| `A1` | 207 |
| `A2` | 147 |
| `S4` | 125 |
| `A3` | 96 |

`flora`, 25 distinct values, most common first:

| Value | Rows |
|---|---|
| `71` | 32,443 |
| `61` | 19,603 |
| `0` | 10,711 |
| `73` | 7,385 |
| `92` | 6,086 |
| `72` | 4,341 |
| `None` | 3,873 |
| `93` | 2,514 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 89,635 `POLYGON`.
- Extent (EPSG:4026): x 69,339 to 333,395 m, y 37,096 to 372,289 m (264.1 × 335.2 km).
- Polygon area: median 15,951 m², range 1 m² to 1.00 km².
<!-- geometry:end -->

<!-- styles:start -->
## Styles

`styles/default.json` is the default style, converted from the publisher's
GeoServer SLD where one exists.

- `styles/age.json` colours by `vârsta`, five classes at the measured quintiles.
<!-- styles:end -->

## Data quality

- Every row has a geometry: the Parquet footer statistics record no nulls
  in `geometry`.
- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- `proprietat` carry one value throughout, so they cannot discriminate.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/moldsilva/specii_de_baza2025/moldsilva_specii_de_baza2025.parquet');
```

Distribution of `consistent`:

```sql
SELECT "consistent", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/moldsilva/specii_de_baza2025/moldsilva_specii_de_baza2025.parquet')
GROUP BY 1 ORDER BY n DESC;
```

## Spatial filtering

The file is Hilbert-ordered and has a `bbox` covering column. Filter on `bbox`
before the exact predicate. The query and its measured speed-up are in the
catalog guide's [Spatial filtering](../../AGENTS.md#spatial-filtering) section.

## Related collections

The other collections in `moldsilva` are listed in the [subcatalog guide](../AGENTS.md).
To aggregate by raion or municipality, join to `cadastru/uat2`, which is also
EPSG:4026. The bbox-prefiltered join is in the catalog guide's
[Joins](../../AGENTS.md#joins) section.
