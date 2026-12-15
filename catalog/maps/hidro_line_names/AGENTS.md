# AGENTS.md — Map 1:50 000: Hydrography names

## Despre date / О данных / About the data

**RO.** Harta 1:50 000: Denumiri hidrografice. Conține 631 linii extrase din
spațiul de lucru `maps` al serverului geodata.gov.md prin WFS 2.0.0 la data de
2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99 / Moldova
TM (EPSG:4026).

**RU.** Карта 1:50 000: Названия гидрографических объектов. Содержит 631
линий, извлечённых из рабочего пространства `maps` сервера geodata.gov.md
через WFS 2.0.0 от 2026-08-16. Координаты сохранены в исходной системе
MOLDREF99 / Moldova TM (EPSG:4026).

**EN.** Map 1:50 000: Hydrography names. Holds 631 lines extracted from the
`maps` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16. Coordinates
are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`631` features extracted from `maps:hidro_line_names` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/maps/hidro_line_names/maps_hidro_line_names.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `nam` | VARCHAR | 107 distinct values; most frequent `Nistru`, `Răut`, `Camenca` |
| `geometry` | GEOMETRY('OGC:CRS84') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 631 `LINESTRING`.
- Extent (EPSG:4026): x 68,577 to 333,402 m, y 41,858 to 373,076 m (264.8 × 331.2 km).
- Line length: median 2,505 m, range 0 m to 141.85 km.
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
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/maps/hidro_line_names/maps_hidro_line_names.parquet');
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
