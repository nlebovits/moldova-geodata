# AGENTS.md — Inundatii la ruperea barajelor

## Despre date / О данных / About the data

**RO.** Inundatii la ruperea barajelor. Conține 17 poligoane extrase din
spațiul de lucru `risk` al serverului geodata.gov.md prin WFS 2.0.0 la data de
2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99 / Moldova
TM (EPSG:4026).

**RU.** Затопление при прорыве плотин. Содержит 17 полигонов, извлечённых из
рабочего пространства `risk` сервера geodata.gov.md через WFS 2.0.0 от
2026-08-16. Координаты сохранены в исходной системе MOLDREF99 / Moldova TM
(EPSG:4026).

**EN.** Dam-break flooding. Holds 17 polygons extracted from the `risk`
workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16. Coordinates are kept
in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`17` features extracted from `risk:All_Rivers_Dam_Breach` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/risk/all_rivers_dam_breach/risk_all_rivers_dam_breach.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `objectid` | BIGINT | 17 distinct values; range 1 to 17 |
| `river` | VARCHAR | 17 distinct values, one per row; for example `Bic`, `Botna`, `Calmatui` |
| `shape_length` | DOUBLE | 17 distinct values; range 5,083.64 to 1.85294e+06 |
| `shape_area` | DOUBLE | 17 distinct values; range 269,443 to 1.22092e+08 |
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

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 16 `MULTIPOLYGON`, 1 `POLYGON`.
- Extent (EPSG:4026): x 97,742 to 301,895 m, y 65,669 to 369,259 m (204.2 × 303.6 km).
- Polygon area: median 7.15 km², range 0.27 km² to 122.13 km².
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
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/risk/all_rivers_dam_breach/risk_all_rivers_dam_breach.parquet');
```

Distribution of `objectid`:

```sql
SELECT "objectid", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/risk/all_rivers_dam_breach/risk_all_rivers_dam_breach.parquet')
GROUP BY 1 ORDER BY n DESC;
```

## Spatial filtering

The file is Hilbert-ordered and has a `bbox` covering column. Filter on `bbox`
before the exact predicate. The query and its measured speed-up are in the
catalog guide's [Spatial filtering](../../AGENTS.md#spatial-filtering) section.

## Related collections

The other collections in `risk` are listed in the [subcatalog guide](../AGENTS.md).
To aggregate by raion or municipality, join to `cadastru/uat2`, which is also
EPSG:4026. The bbox-prefiltered join is in the catalog guide's
[Joins](../../AGENTS.md#joins) section.
