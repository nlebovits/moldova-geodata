# AGENTS.md — Fondul Silvic (ICAS)

## Despre date / О данных / About the data

**RO.** Fondul Silvic (ICAS). Conține 3 567 poligoane extrase din spațiul de
lucru `moldsilva` al serverului geodata.gov.md prin WFS 2.0.0 la data de
2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99 / Moldova
TM (EPSG:4026).

**RU.** Лесной фонд (ICAS). Содержит 3 567 полигонов, извлечённых из рабочего
пространства `moldsilva` сервера geodata.gov.md через WFS 2.0.0 от 2026-08-16.
Координаты сохранены в исходной системе MOLDREF99 / Moldova TM (EPSG:4026).

**EN.** Forest fund (ICAS). Holds 3 567 polygons extracted from the
`moldsilva` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16.
Coordinates are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`3,567` features extracted from `moldsilva:fondul_silvic` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/moldsilva/fondul_silvic/moldsilva_fondul_silvic.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `intreprinderea_silvica` | VARCHAR | 24 distinct values; most frequent `Tighina`, `Hincesti-Silva`, `Silva-Centru Ungheni` |
| `trupul` | VARCHAR | 3,143 distinct values; most frequent `TR. La Iaz`, `Tr. La Iaz`, `Tr. Ponoare` |
| `proprietate` | VARCHAR | A single value throughout: `Moldsilva` |
| `suprafata` | VARCHAR | 2,895 distinct values; most frequent `1 ha`, `12 ha`, `7.7 ha` |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`intreprinderea_silvica`, 24 distinct values, most common first:

| Value | Rows |
|---|---|
| `Tighina` | 289 |
| `Hincesti-Silva` | 250 |
| `Silva-Centru Ungheni` | 245 |
| `Silva-Sud Cahul` | 245 |
| `Chisinau` | 238 |
| `Balti` | 235 |
| `Soroca` | 229 |
| `Glodeni` | 224 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 3,565 `MULTIPOLYGON`, 2 `GEOMETRYCOLLECTION`.
- Extent (EPSG:4026): x 69,339 to 333,349 m, y 37,096 to 372,289 m (264.0 × 335.2 km).
- Polygon area: median 0.26 km², range 120 m² to 55.74 km².
<!-- geometry:end -->

## Data quality

- Every row has a geometry: the Parquet footer statistics record no nulls
  in `geometry`.
- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- `proprietate` carry one value throughout, so they cannot discriminate.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/moldsilva/fondul_silvic/moldsilva_fondul_silvic.parquet');
```

Distribution of `intreprinderea_silvica`:

```sql
SELECT "intreprinderea_silvica", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/moldsilva/fondul_silvic/moldsilva_fondul_silvic.parquet')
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
