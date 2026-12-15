# AGENTS.md — SewerAppurtenance

## Despre date / О данных / About the data

**RO.** Accesoriu de canalizare. Conține 49 puncte extrase din spațiul de
lucru `utilities` al serverului geodata.gov.md prin WFS 2.0.0 la data de
2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99 / Moldova
TM (EPSG:4026).

**RU.** Арматура канализации. Содержит 49 точек, извлечённых из рабочего
пространства `utilities` сервера geodata.gov.md через WFS 2.0.0 от 2026-08-16.
Координаты сохранены в исходной системе MOLDREF99 / Moldova TM (EPSG:4026).

**EN.** Sewer appurtenance. Holds 49 points extracted from the `utilities`
workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16. Coordinates are kept
in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`49` features extracted from `utilities:SewerAppurtenance` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/utilities/sewerappurtenance/utilities_sewerappurtenance.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `appurtenanceType` | VARCHAR | 4 distinct values; most frequent `pump`, `catchBasin`, `cleanOut` |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`appurtenanceType`, 4 distinct values, most common first:

| Value | Rows |
|---|---|
| `pump` | 20 |
| `catchBasin` | 16 |
| `cleanOut` | 7 |
| `dischargeStructure` | 5 |
| `None` | 1 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 49 `POINT`.
- Extent (EPSG:4026): x 116,861 to 234,288 m, y 80,710 to 338,840 m (117.4 × 258.1 km).
<!-- geometry:end -->

## Data quality

- Every row has a geometry: the Parquet footer statistics record no nulls
  in `geometry`.
- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/utilities/sewerappurtenance/utilities_sewerappurtenance.parquet');
```

Distribution of `appurtenanceType`:

```sql
SELECT "appurtenanceType", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/utilities/sewerappurtenance/utilities_sewerappurtenance.parquet')
GROUP BY 1 ORDER BY n DESC;
```

## Spatial filtering

The file is Hilbert-ordered and has a `bbox` covering column. Filter on `bbox`
before the exact predicate. The query and its measured speed-up are in the
catalog guide's [Spatial filtering](../../AGENTS.md#spatial-filtering) section.

## Related collections

The other collections in `utilities` are listed in the [subcatalog guide](../AGENTS.md).
To aggregate by raion or municipality, join to `cadastru/uat2`, which is also
EPSG:4026. The bbox-prefiltered join is in the catalog guide's
[Joins](../../AGENTS.md#joins) section.
