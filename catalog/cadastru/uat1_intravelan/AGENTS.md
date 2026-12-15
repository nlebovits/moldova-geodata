# AGENTS.md — UAT-1 (intravelanul localitatii)

## Despre date / О данных / About the data

**RO.** UAT-1 (intravelanul localitatii). Conține 1 468 poligoane extrase din
spațiul de lucru `cadastru_data` al serverului geodata.gov.md prin WFS 2.0.0
la data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99
/ Moldova TM (EPSG:4026).

**RU.** АТЕ-1 (границы населённого пункта). Содержит 1 468 полигонов,
извлечённых из рабочего пространства `cadastru_data` сервера geodata.gov.md
через WFS 2.0.0 от 2026-08-16. Координаты сохранены в исходной системе
MOLDREF99 / Moldova TM (EPSG:4026).

**EN.** ATU-1 (locality built-up area). Holds 1 468 polygons extracted from
the `cadastru_data` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16.
Coordinates are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`1,468` features extracted from `cadastru_data:UAT1_intravelan` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/cadastru/uat1_intravelan/cadastru_data_uat1_intravelan.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `name` | VARCHAR | 1,466 distinct values; most frequent `r-nul Dondușeni, `, `r-nul Drochia, `, `UTA Găgăuzia,  com. Congazcicul de Sus` |
| `name_up` | VARCHAR | 1,466 distinct values; most frequent `R-NUL DONDUȘENI, `, `R-NUL DROCHIA, `, `MUN. BĂLȚI, ` |
| `aria` | VARCHAR | 482 distinct values; most frequent `121 ha`, `5 ha`, `33 ha` |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 1,150 `POLYGON`, 318 `MULTIPOLYGON`.
- Extent (EPSG:4026): x 69,521 to 332,273 m, y 37,179 to 372,139 m (262.8 × 335.0 km).
- Polygon area: median 1.26 km², range 2,683 m² to 122.97 km².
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
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/cadastru/uat1_intravelan/cadastru_data_uat1_intravelan.parquet');
```

## Spatial filtering

The file is Hilbert-ordered and has a `bbox` covering column. Filter on `bbox`
before the exact predicate. The query and its measured speed-up are in the
catalog guide's [Spatial filtering](../../AGENTS.md#spatial-filtering) section.

## Related collections

The other collections in `cadastru` are listed in the [subcatalog guide](../AGENTS.md).
To aggregate by raion or municipality, join to `cadastru/uat2`, which is also
EPSG:4026. The bbox-prefiltered join is in the catalog guide's
[Joins](../../AGENTS.md#joins) section.
