# AGENTS.md — Rgn Pgtgeo

## Despre date / О данных / About the data

**RO.** pgtgeo. Conține 45 259 puncte extrase din spațiul de lucru `rgn` al
serverului geodata.gov.md prin WFS 2.0.0 la data de 2026-08-16. Coordonatele
sunt păstrate în sistemul sursă MOLDREF99 / Moldova TM (EPSG:4026).

**RU.** pgtgeo. Содержит 45 259 точек, извлечённых из рабочего пространства
`rgn` сервера geodata.gov.md через WFS 2.0.0 от 2026-08-16. Координаты
сохранены в исходной системе MOLDREF99 / Moldova TM (EPSG:4026).

**EN.** pgtgeo. Holds 45 259 points extracted from the `rgn` workspace of
geodata.gov.md over WFS 2.0.0 on 2026-08-16. Coordinates are kept in the
source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`45,259` features extracted from `rgn:pgtgeo` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/rgn/pgtgeo/rgn_pgtgeo.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `idpct` | BIGINT | 39,008 distinct values; range 1 to 183,318 |
| `nrservtemp` | VARCHAR | 21,081 distinct values; most frequent `Б/№`, `1`, `2` |
| `denumproprom` | VARCHAR | 1,689 distinct values; most frequent `Bic`, `Podis Dumbrava Noua`, `Budai` |
| `nrmarc` | VARCHAR | 1,426 distinct values; most frequent `0`, `0 `, `11640` |
| `tipcent` | VARCHAR | 165 distinct values; most frequent `5г.р.`, `M1`, `6г.р.` |
| `starea` | VARCHAR | 5 distinct values; most frequent `Necercetat`, `Păstrat`, `Nedepistat` |
| `clasa` | VARCHAR | 43 distinct values |
| `locatia` | VARCHAR | 12,603 distinct values |
| `abris` | VARCHAR | 12,817 distinct values; most frequent `11285_2679.bmp`, `11285_2681.bmp`, `11285_2682.bmp` |
| `e` | DOUBLE | 33,097 distinct values; range -37,867.1 to 6.2839e+06 |
| `n` | DOUBLE | 33,727 distinct values; range -0 to 5.37665e+06 |
| `hn` | DOUBLE | 31,728 distinct values; range -33.424 to 428.221 |
| `codclasnivhn` | BIGINT | 27 distinct values; range 1 to 229 |
| `codlucru` | BIGINT | 10,301 distinct values; range 0 to 978,038 |
| `n99` | DOUBLE | 36,912 distinct values; range 31,843.6 to 3.55991e+06 |
| `e99` | DOUBLE | 36,754 distinct values; range 64,573 to 337,308 |
| `he` | DOUBLE | 23,228 distinct values; range -0 to 1,095.5 |
| `hemet` | BIGINT | 4 distinct values; range 1 to 4 |
| `codclasne99` | BIGINT | 34 distinct values. **The source publishes no code list**, so the meaning is unknown |
| `registerdate` | TIMESTAMP | 924 distinct values |
| `username` | VARCHAR | 6 distinct values; most frequent `IMONIN`, `COTOROBAI`, `CASTORNAIA` |
| `lastchangedate` | TIMESTAMP | 2,040 distinct values |
| `lastchangeuser` | VARCHAR | 7 distinct values; most frequent `GEODEZYREG`, `AVERBUHS`, `SYS` |
| `name` | VARCHAR | 578 distinct values |
| `note` | VARCHAR | 923 distinct values |
| `nrserv_ucase` | VARCHAR | 21,000 distinct values; most frequent `Б/№`, `1`, `2` |
| `denumpropr_ucase` | VARCHAR | 1,688 distinct values; most frequent `BIC`, `PODIS DUMBRAVA NOUA`, `BUDAI` |
| `description` | VARCHAR | 43,879 distinct values |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`starea`, 5 distinct values, most common first:

| Value | Rows |
|---|---|
| `Necercetat` | 25,415 |
| `Păstrat` | 16,987 |
| `Nedepistat` | 1,796 |
| `Distrus` | 972 |
| `S-a păstrat centrul de jos` | 89 |

`hemet`, 4 distinct values, most common first:

| Value | Rows |
|---|---|
| `2` | 17,242 |
| `1` | 14,402 |
| `3` | 13,594 |
| `4` | 21 |

`username`, 6 distinct values, most common first:

| Value | Rows |
|---|---|
| `IMONIN` | 28,220 |
| `COTOROBAI` | 8,890 |
| `CASTORNAIA` | 3,944 |
| `SYSTEM` | 2,414 |
| `None` | 1,518 |
| `ADORIN` | 264 |
| `MARCOVA` | 9 |

`lastchangeuser`, 7 distinct values, most common first:

| Value | Rows |
|---|---|
| `GEODEZYREG` | 31,555 |
| `AVERBUHS` | 7,944 |
| `None` | 2,347 |
| `SYS` | 1,629 |
| `CASTORNAIA` | 931 |
| `MARCOVA` | 364 |
| `SYSTEM` | 281 |
| `COTOROBAI` | 208 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 45,259 `POINT`.
- Extent (EPSG:4026): x 64,573 to 337,308 m, y 31,844 to 3,559,913 m (272.7 × 3,528.1 km).
<!-- geometry:end -->

<!-- styles:start -->
## Styles

`styles/default.json` is the default style, converted from the publisher's
GeoServer SLD where one exists.

- `styles/condition.json` colours by `starea`, one colour per value.
<!-- styles:end -->

## Data quality

- Every row has a geometry: the Parquet footer statistics record no nulls
  in `geometry`.
- Feature count matches the server's `resultType=hits` exactly, so nothing was
  lost to a capped WFS response.
- One point (`idpct` 40500, `nrservtemp` 7564) has `n99` 3,559,912.896, as the
  source serves it. Every other point's `n99` is at most 376,263, so this one
  plots about 3,200 km north of Moldova, and the collection's spatial extent
  runs to 77° N because of it. Add `WHERE n99 < 400000` before mapping.
- `codclasne99` carry codes the source never defines. They are preserved verbatim
  without interpretation.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/rgn/pgtgeo/rgn_pgtgeo.parquet');
```

Distribution of `starea`:

```sql
SELECT "starea", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/rgn/pgtgeo/rgn_pgtgeo.parquet')
GROUP BY 1 ORDER BY n DESC;
```

## Spatial filtering

The file is Hilbert-ordered and has a `bbox` covering column. Filter on `bbox`
before the exact predicate. The query and its measured speed-up are in the
catalog guide's [Spatial filtering](../../AGENTS.md#spatial-filtering) section.

## Related collections

The other collections in `rgn` are listed in the [subcatalog guide](../AGENTS.md).
To aggregate by raion or municipality, join to `cadastru/uat2`, which is also
EPSG:4026. The bbox-prefiltered join is in the catalog guide's
[Joins](../../AGENTS.md#joins) section.
