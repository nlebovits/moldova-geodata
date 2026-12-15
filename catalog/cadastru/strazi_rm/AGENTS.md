# AGENTS.md — Strazi (segmentele strazilor)

## Despre date / О данных / About the data

**RO.** Strazi (segmentele strazilor). Conține 35 104 linii extrase din
spațiul de lucru `cadastru_data` al serverului geodata.gov.md prin WFS 2.0.0
la data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99
/ Moldova TM (EPSG:4026).

**RU.** Улицы (сегменты улиц). Содержит 35 104 линий, извлечённых из рабочего
пространства `cadastru_data` сервера geodata.gov.md через WFS 2.0.0 от
2026-08-16. Координаты сохранены в исходной системе MOLDREF99 / Moldova TM
(EPSG:4026).

**EN.** Streets (street segments). Holds 35 104 lines extracted from the
`cadastru_data` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16.
Coordinates are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`35,104` features extracted from `cadastru_data:Strazi_RM` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/cadastru/strazi_rm/cadastru_data_strazi_rm.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `gfullname` | VARCHAR | 35,104 distinct values |
| `gfullname_up` | VARCHAR | 35,104 distinct values |
| `streetname` | VARCHAR | 7,927 distinct values; most frequent `str. Mihai Eminescu`, `str. Ion Creangă`, `str. Păcii` |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 25,584 `MULTILINESTRING`, 9,520 `LINESTRING`.
- Extent (EPSG:4026): x 72,697 to 332,307 m, y 37,235 to 372,119 m (259.6 × 334.9 km).
- Line length: median 492 m, range 5 m to 21.52 km.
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
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/cadastru/strazi_rm/cadastru_data_strazi_rm.parquet');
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
