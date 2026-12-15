# AGENTS.md — Cadastru Data Uat1

## Despre date / О данных / About the data

**RO.** UAT-1 (oraşele, comune şi sate). Conține 895 poligoane extrase din
spațiul de lucru `cadastru_data` al serverului geodata.gov.md prin WFS 2.0.0
la data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99
/ Moldova TM (EPSG:4026).

**RU.** АТЕ-1 (города, коммуны и сёла). Содержит 895 полигонов, извлечённых из
рабочего пространства `cadastru_data` сервера geodata.gov.md через WFS 2.0.0
от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 / Moldova TM
(EPSG:4026).

**EN.** ATU-1 (towns, communes and villages). Holds 895 polygons extracted
from the `cadastru_data` workspace of geodata.gov.md over WFS 2.0.0 on
2026-08-16. Coordinates are kept in the source system, MOLDREF99 / Moldova TM
(EPSG:4026).

## Overview

<!-- What this collection contains and when to use it. -->

## Access

<!-- Working code to load the data (e.g. DuckDB SQL, Python). -->

## Schema

<!-- Field names, types, meanings, and any coded or sentinel values. -->

<!-- geometry:start -->
## Geometry

Measured over every row of the published file by `tools/measure_geometry.py`.

- Types: 895 `MULTIPOLYGON`.
- Extent (EPSG:4026): x 67,616 to 335,583 m, y 36,597 to 373,131 m (268.0 × 336.5 km).
- Polygon area: median 29.88 km², range 1.88 km² to 164.15 km².
<!-- geometry:end -->

## Data quality

<!-- Privacy suppressions, known quirks, CRS/units, and other caveats. -->

## Example queries

<!-- Practical, working analysis examples. -->

## Related collections

<!-- Cross-references and join keys to complementary collections. -->
