#!/usr/bin/env python3
"""Add a second, data-driven style where a collection has a column worth mapping.

Each collection had one style, the publisher's SLD converted to MapLibre. In
21 collections a column carries information that style does not show: the
CORINE level-1 class, pipe material, manhole type, forest stand age, the
surveyed condition of a geodetic mark, spot elevation. Each gets one extra
style here. The publisher's style keeps the `default` role.

Categorical styles take every value from the data, so none is guessed.
Graduated styles break at the measured quintiles of the positive values;
zero and missing values draw grey, because the source does not say what 0
means. The colours are:

* CORINE level 1: the EEA nomenclature colours of classes 1-5, as used by
  the level-3 codes in the default style (112 #ff0000 ... 511 #00ccf2 there;
  the level-1 heads are 1 #e6004d, 2 #ffffa8, 3 #80ff00, 4 #a6a6ff, 5 #00ccf2).
* Condition of a geodetic mark: green for preserved or good, red for
  destroyed, orange for not found, grey for not surveyed. This follows the
  meaning of the value text itself.
* Everything else: Okabe-Ito, which stays distinguishable with colour vision
  deficiency. Missing values draw grey.
* Graduated: viridis, five classes.

    python3 tools/add_styles.py SRC_DIR
    .venv/bin/python tools/refresh_asset_digests.py

SRC_DIR holds the published GeoParquet in the catalog layout. Idempotent.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog"
OKABE_ITO = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#000000",
             "#F0E442", "#882255"]
VIRIDIS = ["#fde725", "#5ec962", "#21918c", "#3b528b", "#440154"]
MISSING = "#b0b0b0"
CLC = {"ARTIFICIAL SURFACES": "#e6004d", "AGRICULTURAL AREAS": "#ffffa8",
       "FOREST AND SEMI-NATURAL AREAS": "#80ff00", "WETLANDS": "#a6a6ff", "WATER BODIES": "#00ccf2"}
CONDITION = {
    "Păstrat": "#1a9850", "S-a păstrat centrul de jos": "#91cf60", "Nedepistat": "#fc8d59",
    "Distrus": "#d73027", "Necercetat": "#9e9e9e",
    "Сохранен": "#1a9850", "Сохранен. Только нижний центр": "#91cf60", "Не найден": "#fc8d59",
    "Утрачен": "#d73027", "Не обследован": "#9e9e9e",
    "bună": "#1a9850", "nedepistat": "#fc8d59", "distrus": "#d73027",
}

LEVEL1 = ("level-1", "CORINE level-1 class", "level_1", "categorical", CLC)
SPECS = {
    "corine/clc_2000_aggregate": [LEVEL1],
    "corine/clc_2000_aggregate_pilot": [LEVEL1],
    "corine/clc_2018_aggregate": [LEVEL1],
    "corine/clc_2018_aggregate_pilot": [LEVEL1],
    "corine/clc_2023_aggregate": [LEVEL1],
    "corine/change_2018_2000_aggregate": [LEVEL1],
    "corine/change_2018_2023_aggregate": [LEVEL1],
    "utilities/sewerpipe": [("material", "Pipe material", "pipeMaterialType", "categorical", None),
                            ("diameter", "Pipe diameter", "pipeDiameter", "graduated", None)],
    "utilities/waterpipe": [("material", "Pipe material", "pipeMaterialType", "categorical", None),
                            ("diameter", "Pipe diameter", "pipeDiameter", "graduated", None)],
    "utilities/sewermanhole": [("type", "Manhole or handhole", "manholeType", "categorical", None)],
    "utilities/watermanhole": [("type", "Manhole or handhole", "manholeType", "categorical", None)],
    "moldsilva/specii_de_baza": [("age", "Stand age (virsta)", "virsta", "graduated", None)],
    "moldsilva/specii_de_baza2025": [("age", "Stand age (vârsta)", "vârsta", "graduated", None)],
    "moldsilva/combaterea_daunatori_2020": [
        ("district", "Forest district (ocolul_silvic)", "ocolul_silvic", "categorical", None)],
    "rgn/pgtgeo": [("condition", "Mark condition (starea)", "starea", "categorical", CONDITION)],
    "rgn/pgtgeo_old": [("condition", "Mark condition (starea)", "starea", "categorical", CONDITION)],
    "rgn/rgn1_newview_v2": [("condition", "Mark condition", "Starea punctului", "categorical", CONDITION)],
    "rgn/rgn2_newview_v2": [("condition", "Mark condition", "Starea punctului", "categorical", CONDITION)],
    "maps/control_point": [("elevation", "Spot elevation", "elevation", "graduated", None)],
}


def q(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def colour_expr(con, src: Path, column: str, kind: str, fixed: dict | None):
    get = ["get", column]
    if kind == "categorical":
        values = [v for (v,) in con.execute(
            f"SELECT {q(column)} v FROM read_parquet('{src}') WHERE v IS NOT NULL "
            "GROUP BY v ORDER BY count(*) DESC, v").fetchall()]
        if fixed:
            missing = [v for v in values if v not in fixed]
            if missing:
                raise SystemExit(f"{src}: no colour for {missing}")
            pairs = [(v, fixed[v]) for v in values]
        else:
            if len(values) > len(OKABE_ITO):
                raise SystemExit(f"{src}: {len(values)} values for {column}")
            pairs = list(zip(values, OKABE_ITO))
        expr = ["match", get]
        for v, c in pairs:
            expr += [v, c]
        return expr + [MISSING], [{"value": v, "color": c} for v, c in pairs]
    # Quintiles of the positive values. A zero diameter or age is drawn grey
    # with the missing values: what 0 means is not documented by the source.
    lo, hi, breaks = con.execute(
        f"SELECT min({q(column)}) FILTER ({q(column)} > 0), max({q(column)}), "
        f"quantile_cont({q(column)}, [0.2, 0.4, 0.6, 0.8]) FILTER ({q(column)} > 0) "
        f"FROM read_parquet('{src}')").fetchone()
    breaks = sorted({round(b) for b in breaks})
    expr = ["step", ["to-number", get], VIRIDIS[0]]
    for b, c in zip(breaks, VIRIDIS[1:]):
        expr += [b, c]
    edges = [lo, *breaks, hi]
    classes = [{"from": a, "to": b, "color": c} for a, b, c in zip(edges, edges[1:], VIRIDIS)]
    classes.append({"value": "0 or missing", "color": MISSING})
    return (["case", ["any", ["==", get, None], ["<=", ["to-number", get], 0]], MISSING, expr],
            classes)


def build(default: dict, layer: str, kind_of: str, colour) -> dict:
    src = next(iter(default["sources"]))
    base = {"source": src, "source-layer": layer}
    if kind_of == "fill":
        layers = [{"id": "fill", "type": "fill", **base,
                   "paint": {"fill-color": colour, "fill-opacity": 0.8}},
                  {"id": "outline", "type": "line", **base,
                   "paint": {"line-color": "#444444", "line-width": 0.4,
                             # Faded in from zoom 8: at national scale the
                             # outlines of small polygons hide the fill.
                             "line-opacity": ["interpolate", ["linear"], ["zoom"], 8, 0, 12, 0.6]}}]
    elif kind_of == "line":
        layers = [{"id": "line", "type": "line", **base,
                   "paint": {"line-color": colour,
                             "line-width": ["interpolate", ["linear"], ["zoom"], 10, 1, 16, 4]}}]
    else:
        layers = [{"id": "point", "type": "circle", **base,
                   "paint": {"circle-color": colour,
                             "circle-radius": ["interpolate", ["linear"], ["zoom"], 6, 2.5, 14, 6],
                             "circle-stroke-color": "#ffffff", "circle-stroke-width": 0.8}}]
    return {"version": 8, "sources": default["sources"], "layers": layers}


STYLES_START, STYLES_END = "<!-- styles:start -->", "<!-- styles:end -->"


def guide_section(entries: list[str]) -> str:
    return (f"{STYLES_START}\n## Styles\n\n"
            "`styles/default.json` is the default style, converted from the publisher's\n"
            "GeoServer SLD where one exists.\n\n"
            + "\n".join(entries) + f"\n{STYLES_END}\n")


def main() -> None:
    srcdir = Path(sys.argv[1])
    con = duckdb.connect()
    added = 0
    for rel, specs in SPECS.items():
        cdir = CATALOG / rel
        cpath = cdir / "collection.json"
        doc = json.loads(cpath.read_text())
        default = json.loads((cdir / "styles" / "default.json").read_text())
        layer = next(lk for lk in doc["links"] if lk["rel"] == "pmtiles")["pmtiles:layers"][0]
        kinds = {lyr["type"] for lyr in default["layers"]}
        kind_of = "fill" if "fill" in kinds and "circle" not in kinds else (
            "line" if "line" in kinds and "circle" not in kinds else "circle")
        src = next((srcdir / rel).glob("*.parquet"))
        entries = []
        for name, title, column, kind, fixed in specs:
            colour, classes = colour_expr(con, src, column, kind, fixed)
            style = build(default, layer, kind_of, colour)
            style["name"] = f"{doc['title']}: {title}"
            style["metadata"] = {"portolan:column": column, "portolan:classification": kind,
                                 "portolan:classes": classes}
            (cdir / "styles" / f"{name}.json").write_text(
                json.dumps(style, indent=2, ensure_ascii=False) + "\n")
            how = ("one colour per value" if kind == "categorical"
                   else "five classes at the measured quintiles")
            style["metadata"]["description"] = (
                f"MapLibre style colouring {doc['title']} by `{column}`, {how}. "
                "The publisher's cartography is the `default` style.")
            (cdir / "styles" / f"{name}.json").write_text(
                json.dumps(style, indent=2, ensure_ascii=False) + "\n")
            doc["assets"][f"styles/{name}"] = {
                "href": f"./styles/{name}.json",
                "type": "application/vnd.mapbox.style+json",
                "title": title,
                "roles": ["style"],
                "description": f"MapLibre style colouring {doc['title']} by `{column}`, {how}. "
                               "The publisher's cartography is the `default` style.",
            }
            entries.append(f"- `styles/{name}.json` colours by `{column}`, {how}.")
            added += 1
        guide = cdir / "AGENTS.md"
        text = guide.read_text()
        block = guide_section(entries)
        if STYLES_START in text:
            text = re.sub(rf"{STYLES_START}.*?{STYLES_END}\n", lambda _: block, text, flags=re.S)
        else:
            text = text.replace("\n## Data quality", "\n" + block + "\n## Data quality", 1)
        guide.write_text(text)
        cpath.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
    print(f"styles written: {added}")


if __name__ == "__main__":
    main()
