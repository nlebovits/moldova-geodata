# AGENTS.md — Specii de baza (Fond silvic)

## Despre date / О данных / About the data

**RO.** Specii de baza (Fond silvic). Conține 82 664 poligoane extrase din
spațiul de lucru `moldsilva` al serverului geodata.gov.md prin WFS 2.0.0 la
data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99 /
Moldova TM (EPSG:4026).

**RU.** Основные породы (лесной фонд). Содержит 82 664 полигонов, извлечённых
из рабочего пространства `moldsilva` сервера geodata.gov.md через WFS 2.0.0 от
2026-08-16. Координаты сохранены в исходной системе MOLDREF99 / Moldova TM
(EPSG:4026).

**EN.** Principal tree species (forest fund). Holds 82 664 polygons extracted
from the `moldsilva` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16.
Coordinates are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`82,664` features extracted from `moldsilva:specii_de _baza` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/moldsilva/specii_de_baza/moldsilva_specii_de_baza.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `unitatea_amenajistica` | VARCHAR | 9,091 distinct values; most frequent `1A`, `23A`, `24A` |
| `virsta` | BIGINT | 151 distinct values; range 0 to 197 |
| `specia` | VARCHAR | 73 distinct values; most frequent `SC`, `ST`, `FR` |
| `suprafata` | VARCHAR | 3,810 distinct values; most frequent `0.27 ha`, `0.33 ha`, `0.37 ha` |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 82,642 `MULTIPOLYGON`, 15 `POLYGON`, 7 `GEOMETRYCOLLECTION`.
- Extent (EPSG:4026): x 69,339 to 333,349 m, y 37,096 to 372,289 m (264.0 × 335.2 km).
- Polygon area: median 17,077 m², range 56 m² to 1.03 km².
<!-- geometry:end -->

<!-- styles:start -->
## Styles

`styles/default.json` is the default style, converted from the publisher's
GeoServer SLD where one exists.

- `styles/age.json` colours by `virsta`, five classes at the measured quintiles.
<!-- styles:end -->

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
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/moldsilva/specii_de_baza/moldsilva_specii_de_baza.parquet');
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
