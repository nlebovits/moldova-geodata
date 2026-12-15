# AGENTS.md — Caroiaj Caroiaj Mr99 Retea 500 Lch

## Despre date / О данных / About the data

**RO.** Caroiaj MOLDREF99, rețea 500 m. Conține 13 012 poligoane extrase din
spațiul de lucru `caroiaj` al serverului geodata.gov.md prin WFS 2.0.0 la data
de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99 /
Moldova TM (EPSG:4026).

**RU.** Координатная сетка MOLDREF99, шаг 500 м. Содержит 13 012 полигонов,
извлечённых из рабочего пространства `caroiaj` сервера geodata.gov.md через
WFS 2.0.0 от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 /
Moldova TM (EPSG:4026).

**EN.** Grid MOLDREF99, 500 m spacing. Holds 13 012 polygons extracted from
the `caroiaj` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16.
Coordinates are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`13,012` features extracted from `caroiaj:Caroiaj_MR99_Retea_500_LCh` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/caroiaj/mr99_retea_500_lch/caroiaj_caroiaj_mr99_retea_500_lch.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `fid_` | BIGINT | A single value throughout: `0` |
| `entity` | VARCHAR | A single value throughout: `LWPolyline` |
| `layer` | VARCHAR | 7 distinct values. **The source publishes no code list**, so the meaning is unknown |
| `color` | BIGINT | 7 distinct values; range 1 to 40 |
| `linetype` | VARCHAR | A single value throughout: `Continuous` |
| `elevation` | BIGINT | A single value throughout: `0` |
| `linewt` | BIGINT | A single value throughout: `25` |
| `refname` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `angle` | BIGINT | A single value throughout: `0` |
| `nom` | VARCHAR | 13,003 distinct values; most frequent `71-36`, `71-41`, `71-42` |
| `path` | VARCHAR | A single value throughout: `MultiPolygon?crs=EPSG:4026&field=FID_:long(10,0)&field=Entity:string(16,0)&field=Layer:string(254,0)&field=Color:integer(5,0)&field=Linetype:string(254,0)&field=Elevation:double(18,11)&field=LineWt:integer(5,0)&field=RefName:string(254,0)&field=FID__2:lo` |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`layer`, 7 distinct values, most common first:

| Value | Rows |
|---|---|
| `MR99_Retea_500_LCh` | 8,951 |
| `MR99_Retea_500_LCh_NW` | 1,239 |
| `MR99_Retea_500_LCh_N` | 745 |
| `MR99_Retea_500_LCh_VV` | 704 |
| `MR99_Retea_500_LCh_Cr` | 623 |
| `MR99_Retea_500_LCh_Sn` | 416 |
| `MR99_Retea_500_LCh_Bc` | 334 |

`color`, 7 distinct values, most common first:

| Value | Rows |
|---|---|
| `7` | 8,951 |
| `5` | 1,239 |
| `4` | 745 |
| `40` | 704 |
| `3` | 623 |
| `6` | 416 |
| `1` | 334 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 13,012 `POLYGON`.
- Extent (EPSG:4026): x 217,354 to 255,444 m, y 190,148 to 225,739 m (38.1 × 35.6 km).
- Polygon area: median 62,482 m², range 62,477 m² to 62,497 m².
<!-- geometry:end -->

## Data quality

- Every row has a geometry: the Parquet footer statistics record no nulls
  in `geometry`.
- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- `refname` are empty in every row. The source publishes the columns and no
  values, so treat them as absent.
- `fid_`, `entity`, `linetype`, `elevation`, `linewt`, `angle`, `path` carry one value throughout, so they cannot discriminate.
- `layer` carry codes the source never defines. They are preserved verbatim
  without interpretation.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/caroiaj/mr99_retea_500_lch/caroiaj_caroiaj_mr99_retea_500_lch.parquet');
```

Distribution of `layer`:

```sql
SELECT "layer", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/caroiaj/mr99_retea_500_lch/caroiaj_caroiaj_mr99_retea_500_lch.parquet')
GROUP BY 1 ORDER BY n DESC;
```

## Spatial filtering

The file is Hilbert-ordered and has a `bbox` covering column. Filter on `bbox`
before the exact predicate. The query and its measured speed-up are in the
catalog guide's [Spatial filtering](../../AGENTS.md#spatial-filtering) section.

## Related collections

The other collections in `caroiaj` are listed in the [subcatalog guide](../AGENTS.md).
To aggregate by raion or municipality, join to `cadastru/uat2`, which is also
EPSG:4026. The bbox-prefiltered join is in the catalog guide's
[Joins](../../AGENTS.md#joins) section.
