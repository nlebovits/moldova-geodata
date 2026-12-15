# AGENTS.md — Corine Clc 2023 Aggregate

## Despre date / О данных / About the data

**RO.** Corine Land Cover 2023. Conține 15 866 poligoane extrase din spațiul
de lucru `corine` al serverului geodata.gov.md prin WFS 2.0.0 la data de
2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99 / Moldova
TM (EPSG:4026).

**RU.** Corine Land Cover 2023. Содержит 15 866 полигонов, извлечённых из
рабочего пространства `corine` сервера geodata.gov.md через WFS 2.0.0 от
2026-08-16. Координаты сохранены в исходной системе MOLDREF99 / Moldova TM
(EPSG:4026).

**EN.** Corine Land Cover 2023. Holds 15 866 polygons extracted from the
`corine` workspace of geodata.gov.md over WFS 2.0.0 on 2026-08-16. Coordinates
are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Overview

<!-- What this collection contains and when to use it. -->

## Access

<!-- Working code to load the data (e.g. DuckDB SQL, Python). -->

## Schema

<!-- Field names, types, meanings, and any coded or sentinel values. -->

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 15,864 `MULTIPOLYGON`, 1 `POLYGON`, 1 `GEOMETRYCOLLECTION`.
- Extent (EPSG:4026): x 67,509 to 335,575 m, y 36,354 to 373,225 m (268.1 × 336.9 km).
- Polygon area: median 0.58 km², range 0.25 km² to 1,227.05 km².
<!-- geometry:end -->

<!-- styles:start -->
## Styles

`styles/default.json` is the default style, converted from the publisher's
GeoServer SLD where one exists.

- `styles/level-1.json` colours by `level_1`, one colour per value.
<!-- styles:end -->

## Data quality

<!-- Privacy suppressions, known quirks, CRS/units, and other caveats. -->

## Example queries

<!-- Practical, working analysis examples. -->

## Related collections

<!-- Cross-references and join keys to complementary collections. -->
