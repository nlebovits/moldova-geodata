# AGENTS.md — Map 1:50 000: Building (point)

## Despre date / О данных / About the data

**RO.** Harta 1:50 000: Clădire (punct). Conține 86 453 puncte extrase din
spațiul de lucru `maps` al serverului geodata.gov.md prin WFS 2.0.0 la data de
2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99 / Moldova
TM (EPSG:4026).

**RU.** Карта 1:50 000: Здание (точка). Содержит 86 453 точек, извлечённых из
рабочего пространства `maps` сервера geodata.gov.md через WFS 2.0.0 от
2026-08-16. Координаты сохранены в исходной системе MOLDREF99 / Moldova TM
(EPSG:4026).

**EN.** Map 1:50 000: Building (point). Holds 86 453 points extracted from the
`maps` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16. Coordinates
are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`86,453` features extracted from `maps:building_point` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/maps/building_point/maps_building_point.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `layer_code` | BIGINT | 50 distinct values. **The source publishes no code list**, so the meaning is unknown |
| `remarks` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `text` | VARCHAR | 14 distinct values; most frequent `tract.`, `cresc.anim.`, `şc.` |
| `angle` | DOUBLE | 55,254 distinct values; range -90 to 90 |
| `geometry` | GEOMETRY('OGC:CRS84') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`text`, 14 distinct values, most common first:

| Value | Rows |
|---|---|
| `None` | 85,684 |
| `tract.` | 223 |
| `cresc.anim.` | 155 |
| `şc.` | 128 |
| `dep.` | 66 |
| `epr.apâ` | 64 |
| `avic.` | 37 |
| `hosp.` | 23 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 86,453 `POINT`.
- Extent (EPSG:4026): x 68,860 to 330,510 m, y 36,824 to 373,476 m (261.7 × 336.7 km).
<!-- geometry:end -->

## Data quality

- Every row has a geometry: the Parquet footer statistics record no nulls
  in `geometry`.
- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- `remarks` are empty in every row. The source publishes the columns and no
  values, so treat them as absent.
- `layer_code` carry codes the source never defines. They are preserved verbatim
  without interpretation.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/maps/building_point/maps_building_point.parquet');
```

Distribution of `text`:

```sql
SELECT "text", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/maps/building_point/maps_building_point.parquet')
GROUP BY 1 ORDER BY n DESC;
```

## Spatial filtering

The file is Hilbert-ordered and has a `bbox` covering column. Filter on `bbox`
before the exact predicate. The query and its measured speed-up are in the
catalog guide's [Spatial filtering](../../AGENTS.md#spatial-filtering) section.

## Related collections

The other collections in `maps` are listed in the [subcatalog guide](../AGENTS.md).
To aggregate by raion or municipality, join to `cadastru/uat2`, which is also
EPSG:4026. The bbox-prefiltered join is in the catalog guide's
[Joins](../../AGENTS.md#joins) section.
