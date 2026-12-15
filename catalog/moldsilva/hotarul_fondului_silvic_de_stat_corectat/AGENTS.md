# AGENTS.md — Hotarul Fondului Silvic de Stat_corectat

## Despre date / О данных / About the data

**RO.** Hotarul Fondului Silvic de Stat, corectat. Conține 3 601 poligoane
extrase din spațiul de lucru `moldsilva` al serverului geodata.gov.md prin WFS
2.0.0 la data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă
MOLDREF99 / Moldova TM (EPSG:4026).

**RU.** Граница Государственного лесного фонда, исправленная. Содержит 3 601
полигонов, извлечённых из рабочего пространства `moldsilva` сервера
geodata.gov.md через WFS 2.0.0 от 2026-08-16. Координаты сохранены в исходной
системе MOLDREF99 / Moldova TM (EPSG:4026).

**EN.** State Forest Fund boundary, corrected. Holds 3 601 polygons extracted
from the `moldsilva` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16.
Coordinates are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`3,601` features extracted from `moldsilva:Hotarul Fondului Silvic de Stat_corectat` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/moldsilva/hotarul_fondului_silvic_de_stat_corectat/moldsilva_hotarul_fondului_silvic_de_stat_corectat.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `trupul` | VARCHAR | 3,132 distinct values; most frequent `Tr. La Iaz`, `Tr. La Izvor`, `Tr. Ponoare` |
| `suprafata` | DOUBLE | 3,601 distinct values; range 0.0120033 to 5,574.27 |
| `proprietat` | VARCHAR | A single value throughout: `Moldsilva` |
| `up` | VARCHAR | 83 distinct values; most frequent `UP Fălești`, `UP Cimișlia`, `UP Leova` |
| `data` | VARCHAR | 11 distinct values; most frequent `2015-12-31Z`, `2019-12-31Z`, `2014-12-31Z` |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`data`, 11 distinct values, most common first:

| Value | Rows |
|---|---|
| `2015-12-31Z` | 833 |
| `2019-12-31Z` | 529 |
| `2014-12-31Z` | 420 |
| `2012-12-31Z` | 357 |
| `2016-12-31Z` | 355 |
| `2022-12-31Z` | 287 |
| `2013-12-31Z` | 273 |
| `2020-12-31Z` | 261 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 3,601 `MULTIPOLYGON`.
- Extent (EPSG:4026): x 69,339 to 333,395 m, y 37,096 to 372,289 m (264.1 × 335.2 km).
- Polygon area: median 0.26 km², range 120 m² to 55.74 km².
<!-- geometry:end -->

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
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/moldsilva/hotarul_fondului_silvic_de_stat_corectat/moldsilva_hotarul_fondului_silvic_de_stat_corectat.parquet');
```

Distribution of `data`:

```sql
SELECT "data", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/moldsilva/hotarul_fondului_silvic_de_stat_corectat/moldsilva_hotarul_fondului_silvic_de_stat_corectat.parquet')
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
