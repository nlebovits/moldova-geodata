# Harta de bază 2017 / Базовая карта 2017 / Base map 2017

Ghid pentru agenți / Руководство для агентов / Agent guide: [AGENTS.md](https://data.source.coop/nlebovits/moldova-geodata/maps/base_map_2017/AGENTS.md)

## Despre date / О данных / About the data

**RO.** Harta topografică națională de bază 2017 conține 12,127,863 entități
reunite din 87 straturi WFS. Filtrați după `layer_name`. Coordonatele rămân în
MOLDREF99 / Moldova TM (EPSG:4026).

**RU.** Национальная топографическая базовая карта 2017 года содержит
12,127,863 объектов, объединённых из 87 слоёв WFS. Фильтруйте по `layer_name`.
Координаты сохранены в MOLDREF99 / Moldova TM (EPSG:4026).

**EN.** The 2017 national topographic base map contains 12,127,863 features
merged from 87 WFS layers. Filter by `layer_name`. Coordinates remain in
MOLDREF99 / Moldova TM (EPSG:4026).

## Assets

| File | Features | Contents |
|---|---|---|
| `line/` | 5,954,984 | 69 feature classes, partitioned into 8 spatial cells |
| `base_map_2017_area.parquet` | 3,327,484 | 7 classes, dominated by roof polygons |
| `base_map_2017_point.parquet` | 2,845,395 | 19 classes, plus label noise described below |

The line asset is partitioned because it exceeds 2 GB whole. Each cell averages
486 MB, which is inside the range the Portolan spec recommends.

## The geometry is three-dimensional

Every vertex carries an elevation: the geometries are `MULTIPOLYGON Z`,
`MULTILINESTRING Z`, and `MULTIPOINT Z`, not merely 2D shapes with a `z`
attribute. That is more than the `z` column offers, since it gives elevation
along a feature rather than one value for it.

Tiling discards the third dimension, so the PMTiles are 2D. Read the GeoParquet
if you need the elevations.

This is also the only elevation data this catalog can carry. WCS is disabled on
the source server, so the digital terrain model and its hillshades cannot be
mirrored at all.

## Two defects, recorded rather than repaired

`layer_name` holds an elevation number instead of a feature class on 32,325
rows, all from the spot-height layer, which inflates the point asset's apparent
class count from 19 to 227. Filter on `source_layer` when you need certainty.

Spot-height elevations run to 9,610 m in a country whose highest point is
430 m. The roof polygons top out at a credible 431 m, so the problem is
specific rather than general.

Both come from the source. Deciding what those rows should say would mean
inventing it.

## License and provenance

Published under **CC-BY-4.0**, attributed to the Agenția Geodezie, Cartografie
și Cadastru (AGCC), with Î.S. INGEOCAD as technical operator.

The source service declares `Fees: NONE` and `AccessConstraints: NONE` and
publishes no license text anywhere, so CC-BY-4.0 is this catalog's assertion
rather than AGCC's. See the catalog's
[known-issues.md](https://github.com/nlebovits/moldova-geodata/blob/main/docs/known-issues.md).

Extracted 2026-08-16 over WFS 2.0.0 and verified against the server's own
feature counts. [AGENTS.md](AGENTS.md) has the schema, the join keys, and
worked queries.
