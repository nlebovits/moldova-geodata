# AGENTS.md — Rgn Pgtgeo Old

## Despre date / О данных / About the data

**RO.** pgtgeo-old. Conține 36 673 puncte extrase din spațiul de lucru `rgn`
al serverului geodata.gov.md prin WFS 2.0.0 la data de 2026-08-16.
Coordonatele sunt păstrate în sistemul sursă MOLDREF99 / Moldova TM
(EPSG:4026).

**RU.** pgtgeo-old. Содержит 36 673 точек, извлечённых из рабочего
пространства `rgn` сервера geodata.gov.md через WFS 2.0.0 от 2026-08-16.
Координаты сохранены в исходной системе MOLDREF99 / Moldova TM (EPSG:4026).

**EN.** pgtgeo-old. Holds 36 673 points extracted from the `rgn` workspace of
geodata.gov.md over WFS 2.0.0 on 2026-08-16. Coordinates are kept in the
source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

`36,673` features extracted from `rgn:pgtgeo-old` on the geodata.gov.md GeoServer over
WFS 2.0.0 on 2026-08-16, and verified against the server's own feature count.

Coordinates are **MOLDREF99 / Moldova TM (EPSG:4026)**, in metres, as the source
serves them. A WGS84 envelope matches nothing and raises no error; see the
catalog guide's [Data access](../../AGENTS.md#data-access) section to transform.

## Access

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT *
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/rgn/pgtgeo_old/rgn_pgtgeo_old.parquet')
LIMIT 10;
```

## Schema

| Column | Type | Notes |
|---|---|---|
| `idpct` | BIGINT | 36,673 distinct values; range 1 to 134,459 |
| `nrserv` | VARCHAR | 19,573 distinct values; most frequent `Б/№`, `1`, `2` |
| `denumpropr` | VARCHAR | 1,636 distinct values; most frequent `Recea`, `Budai`, `Hirtop` |
| `nrmarc` | VARCHAR | 1,370 distinct values; most frequent `0`, `14329`, `10730` |
| `tipcent` | VARCHAR | 159 distinct values; most frequent `М1`, `5г.р.`, `8г.р.` |
| `starea` | VARCHAR | 5 distinct values; most frequent `Не обследован`, `Сохранен`, `Не найден` |
| `clasa` | VARCHAR | 34 distinct values |
| `locatia` | VARCHAR | 11,632 distinct values |
| `abris` | VARCHAR | 11,731 distinct values; most frequent `10003_2256.bmp`, `10003_2257.bmp`, `10003_2258.bmp` |
| `e` | DOUBLE | 31,318 distinct values; range -37,867.1 to 6.2839e+06 |
| `n` | DOUBLE | 31,958 distinct values; range -0 to 5.37665e+06 |
| `hn` | DOUBLE | 30,647 distinct values; range -33.424 to 428.221 |
| `codclasniv` | BIGINT | 24 distinct values; range 1 to 25 |
| `codlucru` | BIGINT | 9,542 distinct values; range 0 to 523,992 |
| `n99` | DOUBLE | 35,731 distinct values; range 31,843.6 to 376,263 |
| `e99` | DOUBLE | 35,578 distinct values; range 64,573 to 337,308 |
| `he` | DOUBLE | 22,166 distinct values; range -0 to 460.737 |
| `hemet` | BIGINT | 3 distinct values; range 1 to 3 |
| `codclasne9` | BIGINT | 32 distinct values. **The source publishes no code list**, so the meaning is unknown |
| `registerda` | VARCHAR | 144 distinct values; most frequent `2006/11/22 00:00:00.000`, `2004/06/24 00:00:00.000`, `2004/03/17 00:00:00.000` |
| `username` | VARCHAR | 5 distinct values; most frequent `IMONIN`, `COTOROBAI`, `CASTORNAIA` |
| `lastchange` | VARCHAR | 82 distinct values; most frequent `2007/07/19 00:00:00.000`, `2009/12/01 00:00:00.000`, `2008/10/29 00:00:00.000` |
| `lastchan_1` | VARCHAR | 5 distinct values; most frequent `GEODEZYREG`, `CASTORNAIA`, `MARCOVA` |
| `name` | VARCHAR | 561 distinct values |
| `note` | VARCHAR | 899 distinct values |
| `nrserv_ucase` | VARCHAR | 19,494 distinct values; most frequent `Б/№`, `1`, `2` |
| `denumpropr_ucase` | VARCHAR | 1,635 distinct values; most frequent `RECEA`, `BUDAI`, `HIRTOP` |
| `description` | VARCHAR | 36,672 distinct values |
| `geometry` | GEOMETRY('EPSG:4026') | EPSG:4026, projected, metres |
| `bbox` | STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE) | Bounding box struct written by the extractor for spatial pruning |

### Measured distributions

`starea`, 5 distinct values, most common first:

| Value | Rows |
|---|---|
| `Не обследован` | 20,554 |
| `Сохранен` | 13,965 |
| `Не найден` | 1,328 |
| `Утрачен` | 762 |
| `Сохранен. Только нижний центр` | 64 |

`codclasniv`, 24 distinct values, most common first:

| Value | Rows |
|---|---|
| `4` | 11,569 |
| `10` | 9,508 |
| `14` | 6,780 |
| `7` | 2,138 |
| `3` | 2,017 |
| `9` | 1,373 |
| `13` | 961 |
| `1` | 638 |

`hemet`, 3 distinct values, most common first:

| Value | Rows |
|---|---|
| `3` | 12,861 |
| `2` | 12,090 |
| `1` | 11,722 |

`username`, 5 distinct values, most common first:

| Value | Rows |
|---|---|
| `IMONIN` | 22,173 |
| `COTOROBAI` | 8,889 |
| `CASTORNAIA` | 3,805 |
| `None` | 1,518 |
| `ADORIN` | 279 |
| `MARCOVA` | 9 |

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 36,673 `MULTIPOINT`.
- Extent (EPSG:4026): x 64,573 to 337,308 m, y 31,844 to 376,263 m (272.7 × 344.4 km).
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
- `codclasne9` carry codes the source never defines. They are preserved verbatim
  without interpretation.
- The upstream server answers from several backends that disagree about which
  layers exist. See the catalog's known-issues page.

## Example queries

Row count:

```sql
SELECT count(*) FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/rgn/pgtgeo_old/rgn_pgtgeo_old.parquet');
```

Distribution of `starea`:

```sql
SELECT "starea", count(*) AS n
FROM read_parquet('https://data.source.coop/nlebovits/moldova-geodata/rgn/pgtgeo_old/rgn_pgtgeo_old.parquet')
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
