# AGENTS.md — limitele de gestiune entitatilor silvice RM

## Despre date / О данных / About the data

**RO.** Limitele de gestiune ale entităților silvice din RM. Conține 23
poligoane extrase din spațiul de lucru `moldsilva` al serverului
geodata.gov.md prin WFS 2.0.0 la data de 2026-08-16. Coordonatele sunt
păstrate în sistemul sursă MOLDREF99 / Moldova TM (EPSG:4026).

**RU.** Границы управления лесохозяйственных единиц РМ. Содержит 23 полигонов,
извлечённых из рабочего пространства `moldsilva` сервера geodata.gov.md через
WFS 2.0.0 от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 /
Moldova TM (EPSG:4026).

**EN.** Management boundaries of Moldovan forestry entities. Holds 23 polygons
extracted from the `moldsilva` workspace of geodata.gov.md over WFS 2.0.0 on
2026-08-16. Coordinates are kept in the source system, MOLDREF99 / Moldova TM
(EPSG:4026).

## Overview

`23` features extracted from `moldsilva:limitele_de_gestiune_entitatilor_silvice_RM` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/moldsilva/limitele_de_gestiune_entitatilor_silvice_rm/moldsilva_limitele_de_gestiune_entitatilor_silvice_rm.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `entitatea` | VARCHAR | 23 distinct values, one per row; for example `RN Codrii`, `RN Plaiul Fagului`, `RN Prutul de Jos` |
| `adresa` | VARCHAR | 23 distinct values |
| `e_mail` | VARCHAR | 23 distinct values |
| `contacte` | VARCHAR | 23 distinct values, one per row; for example `0 22 74 69 29`, `0 230 2 61 52`, `0 231 4 37 82` |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`entitatea`, 23 distinct values, most common first:

| Value | Rows |
|---|---|
| `ÎS Glodeni` | 1 |
| `ÎS Chişinău` | 1 |
| `ÎS Orhei` | 1 |
| `ÎS Hînceşti-Silva` | 1 |
| `RN Pădurea Domneasca` | 1 |
| `ÎS Soroca` | 1 |
| `ÎS Silva-Centru Ungheni` | 1 |
| `ÎS Teleneşti` | 1 |

`adresa`, 23 distinct values, most common first:

| Value | Rows |
|---|---|
| `MD 4601, or. Edineţ, Şoseaua Bucovinei, nr.24` | 1 |
| `MD 4400, or. Călăraşi, str. Bojole, nr. 17` | 1 |
| `UTA Găgăuzia, mun. Comrat, str. Tretiacov, nr.123` | 1 |
| `MD 5320 s. Slobozia Mare, str. Nuferilor 1` | 1 |
| `MD 3400 or Hînceşti , Str. A. Marinescu, 14` | 1 |
| `MD 3721, r-nul Strășeni, com. Lozova` | 1 |
| `MD 3500 or. Orhei, Str. V. Lupu 166` | 1 |
| `MD 3603, or. Ungheni, str.Alexandru Cosmescu, nr.1` | 1 |

`e_mail`, 23 distinct values, most common first:

| Value | Rows |
|---|---|
| `straseni@moldsilva.gov.md
` | 1 |
| `soldanesti@moldsilva.gov.md
` | 1 |
| `comrat@moldsilva.gov.md
` | 1 |
| `codrii@moldsilva.gov.md
` | 1 |
| `sil-razeni@moldsilva.gov.md
` | 1 |
| `plaiulfagului@moldsilva.gov.md
` | 1 |
| `prutuldejos@moldsilva.gov` | 1 |
| `hincesti-silva@moldsilva.gov.md
` | 1 |

`contacte`, 23 distinct values, most common first:

| Value | Rows |
|---|---|
| `0 264 2 38 70` | 1 |
| `0 237 2 56 51` | 1 |
| `0 22 74 69 29` | 1 |
| `0 244 2 05 89` | 1 |
| `0 552 5 97 96` | 1 |
| `0 293 6 01 59` | 1 |
| `0 249 2 49 98` | 1 |
| `0 230 2 61 52` | 1 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 23 `MULTIPOLYGON`.
- Extent (EPSG:4026): x 67,618 to 335,583 m, y 36,448 to 373,135 m (268.0 × 336.7 km).
- Polygon area: median 1,030.25 km², range 19.58 km² to 3,094.15 km².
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
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/moldsilva/limitele_de_gestiune_entitatilor_silvice_rm/moldsilva_limitele_de_gestiune_entitatilor_silvice_rm.parquet');
```

Distribution of `entitatea`:

```sql
SELECT "entitatea", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/moldsilva/limitele_de_gestiune_entitatilor_silvice_rm/moldsilva_limitele_de_gestiune_entitatilor_silvice_rm.parquet')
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
