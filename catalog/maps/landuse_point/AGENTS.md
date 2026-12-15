# AGENTS.md — Map 1:50 000: Landuse (point)

## Despre date / О данных / About the data

**RO.** Harta 1:50 000: Folosința terenului (punct). Conține 16 963 puncte
extrase din spațiul de lucru `maps` al serverului geodata.gov.md prin WFS
2.0.0 la data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă
MOLDREF99 / Moldova TM (EPSG:4026).

**RU.** Карта 1:50 000: Землепользование (точка). Содержит 16 963 точек,
извлечённых из рабочего пространства `maps` сервера geodata.gov.md через WFS
2.0.0 от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 /
Moldova TM (EPSG:4026).

**EN.** Map 1:50 000: Landuse (point). Holds 16 963 points extracted from the
`maps` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16. Coordinates
are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`16,963` features extracted from `maps:Landuse_point` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/maps/landuse_point/maps_landuse_point.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `layer_code` | BIGINT | 14 distinct values. **The source publishes no code list**, so the meaning is unknown |
| `remarks` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `height` | BIGINT | 15 distinct values; range 2 to 22 |
| `width` | VARCHAR | 18 distinct values; most frequent `0,2`, `0,12`, `0,15` |
| `distance` | BIGINT | 3 distinct values; range 2 to 4 |
| `species` | VARCHAR | 5 distinct values; most frequent `дуб`, `дуб клен`, `акация` |
| `species_rum` | VARCHAR | 5 distinct values; most frequent `stj.`, `stj. arţ.`, `slcm.` |
| `geometry` | GEOMETRY('OGC:CRS84') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`layer_code`, 14 distinct values, most common first:

| Value | Rows |
|---|---|
| `4025` | 13,649 |
| `4008` | 2,037 |
| `4016` | 637 |
| `4101` | 189 |
| `4203` | 186 |
| `4009` | 184 |
| `4024` | 37 |
| `4204` | 14 |

`height`, 15 distinct values, most common first:

| Value | Rows |
|---|---|
| `None` | 16,913 |
| `10` | 7 |
| `12` | 6 |
| `16` | 6 |
| `13` | 6 |
| `15` | 6 |
| `18` | 4 |
| `19` | 3 |

`width`, 18 distinct values, most common first:

| Value | Rows |
|---|---|
| `None` | 16,913 |
| `0,2` | 7 |
| `0,12` | 6 |
| `0,15` | 5 |
| `0,25` | 4 |
| `0,23` | 4 |
| `0,26` | 4 |
| `0,17` | 3 |

`distance`, 3 distinct values, most common first:

| Value | Rows |
|---|---|
| `None` | 16,914 |
| `3` | 24 |
| `2` | 16 |
| `4` | 9 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 16,963 `POINT`.
- Extent (EPSG:4026): x 75,421 to 320,222 m, y 40,058 to 363,236 m (244.8 × 323.2 km).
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
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/maps/landuse_point/maps_landuse_point.parquet');
```

Distribution of `layer_code`:

```sql
SELECT "layer_code", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/maps/landuse_point/maps_landuse_point.parquet')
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
