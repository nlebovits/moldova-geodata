# AGENTS.md — Primaria Chisinau Fond Construit

## Despre date / О данных / About the data

**RO.** Fond construit, mun. Chișinău. Conține 630 poligoane extrase din
spațiul de lucru `primaria_chisinau` al serverului geodata.gov.md prin WFS
2.0.0 la data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă
MOLDREF99 / Moldova TM (EPSG:4026).

**RU.** Застроенный фонд, мун. Кишинёв. Содержит 630 полигонов, извлечённых из
рабочего пространства `primaria_chisinau` сервера geodata.gov.md через WFS
2.0.0 от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 /
Moldova TM (EPSG:4026).

**EN.** Built fund, Chișinău municipality. Holds 630 polygons extracted from
the `primaria_chisinau` workspace of geodata.gov.md over WFS 2.0.0 on
2026-08-16. Coordinates are kept in the source system, MOLDREF99 / Moldova TM
(EPSG:4026).

## Overview

`630` features extracted from `primaria_chisinau:fond_construit` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/primaria-chisinau/fond_construit/primaria_chisinau_fond_construit.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `fid` | BIGINT | 630 distinct values; range 70 to 17,604 |
| `codcadastr` | VARCHAR | 309 distinct values; most frequent `01002080175.02`, `01002080175.01`, `01002080159.01` |
| `nr_constru` | DOUBLE | 18 distinct values; range 1 to 18 |
| `aria` | VARCHAR | 213 distinct values; most frequent `267 m2`, `193 m2`, `418 m2` |
| `perioada` | VARCHAR | 4 distinct values; most frequent `post 91`, `ante 44`, `44-91` |
| `nivele_supraterane` | BIGINT | 13 distinct values; range 0 to 24 |
| `nivele_subterane` | BIGINT | 2 distinct values; range 0 to 1 |
| `tip_acoperis` | VARCHAR | 5 distinct values; most frequent `acoperis in pante`, `incert`, `terasat` |
| `amplasament_parcela` | VARCHAR | 4 distinct values |
| `functie` | VARCHAR | 12 distinct values; most frequent `incertă`, `rezidențială`, `auxiliară` |
| `apartenenta_stilistica` | VARCHAR | 8 distinct values; most frequent `Eclectic`, `Incert`, `Realism socialist` |
| `valoare_accent` | VARCHAR | 3 distinct values; most frequent `nu`, `arhitectural`, `urbanistic` |
| `calitati_imateriale` | VARCHAR | 3 distinct values; most frequent ``, `Modificat`, `Placa comemorativa` |
| `integrare_context` | VARCHAR | 4 distinct values; most frequent `Neutră în raport cu contextul`, `Incert`, `Reper în raport cu contextul` |
| `terenul_monumentului` | VARCHAR | 2 distinct values; most frequent `ложь`, `истина` |
| `sursa` | VARCHAR | 3 distinct values; most frequent `cadastru`, `topo500`, `investigatii teren` |
| `lastmodifieddatetime` | TIMESTAMP | 82 distinct values |
| `stare_generala` | VARCHAR | 2 distinct values; most frequent `exista`, `demolat` |
| `stare_acoperis` | VARCHAR | 4 distinct values; most frequent `Incert`, `Autentic`, `Mutilat` |
| `stare_fatade` | VARCHAR | 4 distinct values; most frequent `Incert`, `Mutilat`, `Degradat` |
| `note` | VARCHAR | **Empty in every row.** The source publishes the column and no values |
| `componenta_artistica` | VARCHAR | 2 distinct values; most frequent `ложь`, `истина` |
| `imprejmuire` | VARCHAR | 2 distinct values; most frequent `ложь`, `истина` |
| `uuid` | VARCHAR | 563 distinct values; most frequent `bf404604-0d22-4edd-b078-b181b6`, `2296b47c-2f1c-4275-a9c6-897ce0`, `277579d9-dca5-4074-b051-ddae5c` |
| `zona_urbana` | VARCHAR | A single value throughout: `None` |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`nr_constru`, 18 distinct values, most common first:

| Value | Rows |
|---|---|
| `1.0` | 185 |
| `None` | 167 |
| `2.0` | 101 |
| `3.0` | 67 |
| `4.0` | 36 |
| `5.0` | 22 |
| `6.0` | 13 |
| `7.0` | 9 |

`perioada`, 4 distinct values, most common first:

| Value | Rows |
|---|---|
| `post 91` | 351 |
| `ante 44` | 148 |
| `44-91` | 130 |
| `incert` | 1 |

`nivele_supraterane`, 13 distinct values, most common first:

| Value | Rows |
|---|---|
| `1` | 435 |
| `None` | 89 |
| `2` | 56 |
| `3` | 27 |
| `0` | 8 |
| `5` | 3 |
| `4` | 2 |
| `8` | 2 |

`nivele_subterane`, 2 distinct values, most common first:

| Value | Rows |
|---|---|
| `0` | 515 |
| `None` | 89 |
| `1` | 26 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 630 `MULTIPOLYGON`.
- Extent (EPSG:4026): x 232,108 to 233,636 m, y 208,156 to 210,442 m (1.5 × 2.3 km).
- Polygon area: median 43 m², range 0 m² to 4,395 m².
<!-- geometry:end -->

## Data quality

- Every row has a geometry: the Parquet footer statistics record no nulls
  in `geometry`.
- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- `note` are empty in every row. The source publishes the columns and no
  values, so treat them as absent.
- `zona_urbana` carry one value throughout, so they cannot discriminate.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/primaria-chisinau/fond_construit/primaria_chisinau_fond_construit.parquet');
```

Distribution of `nr_constru`:

```sql
SELECT "nr_constru", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/primaria-chisinau/fond_construit/primaria_chisinau_fond_construit.parquet')
GROUP BY 1 ORDER BY n DESC;
```

## Spatial filtering

The file is Hilbert-ordered and has a `bbox` covering column. Filter on `bbox`
before the exact predicate. The query and its measured speed-up are in the
catalog guide's [Spatial filtering](../../AGENTS.md#spatial-filtering) section.

## Related collections

The other collections in `primaria-chisinau` are listed in the [subcatalog guide](../AGENTS.md).
To aggregate by raion or municipality, join to `cadastru/uat2`, which is also
EPSG:4026. The bbox-prefiltered join is in the catalog guide's
[Joins](../../AGENTS.md#joins) section.
