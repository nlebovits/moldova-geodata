# AGENTS.md — Cadastru Data Uat1

Guidance for AI agents and LLMs working with this collection. This file supplements the README with practical, agent-oriented notes. Replace the prompts below with real content; delete anything that does not apply.

## Ce este / Что это / What this is

**RO.** UAT-1 (oraşele, comune şi sate). Conține 895 poligoane extrase din
spațiul de lucru `cadastru_data` al serverului geodata.gov.md prin WFS 2.0.0
la data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă MOLDREF99
/ Moldova TM (EPSG:4026). Fiind proiectate în metri, `ST_Area` întoarce metri
pătrați, iar un predicat spațial scris pentru un dreptunghi WGS84 nu va găsi
nimic și nu va semnala nicio eroare. Secțiunile de mai jos — interogări,
schemă, note — sunt în engleză.

**RU.** АТЕ-1 (города, коммуны и сёла). Содержит 895 полигонов, извлечённых из
рабочего пространства `cadastru_data` сервера geodata.gov.md через WFS 2.0.0
от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 / Moldova TM
(EPSG:4026). Поскольку координаты проекционные и заданы в метрах, `ST_Area`
возвращает квадратные метры, а пространственный предикат, записанный для
прямоугольника в WGS84, не найдёт ничего и не выдаст ошибки. Разделы ниже —
запросы, схема, примечания — на английском языке.

**EN.** ATU-1 (towns, communes and villages). Holds 895 polygons extracted
from the `cadastru_data` workspace of geodata.gov.md over WFS 2.0.0 on
2026-08-16. Coordinates are kept in the source system, MOLDREF99 / Moldova TM
(EPSG:4026). Being projected in metres, `ST_Area` returns square metres, and a
spatial predicate written against a WGS84 envelope will match nothing without
raising an error. The sections below — queries, schema, notes — are in
English.

## Overview

<!-- What this collection contains and when to use it. -->

## Accessing the data

<!-- Working code to load the data (e.g. DuckDB SQL, Python). -->

## Schema & field notes

<!-- Field names, types, meanings, and any coded or sentinel values. -->

## Data quality & usage notes

<!-- Privacy suppressions, known quirks, CRS/units, and other caveats. -->

## Example queries

<!-- Practical, working analysis examples. -->

## Related collections

<!-- Cross-references and join keys to complementary collections. -->
