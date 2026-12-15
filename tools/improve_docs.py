#!/usr/bin/env python3
"""Apply the catalog-grader's documentation and metadata recommendations.

Idempotent. Run from the repository root after tools/migrate_v030.py:

    python3 tools/improve_docs.py
    .venv/bin/python tools/refresh_asset_digests.py

What it changes, and the grader area each one answers:

* Machine contract. Every `table:columns` entry gets a description. Where a
  collection's AGENTS.md schema table carries a measured note, that note is
  used verbatim. `geometry` and `bbox` get fixed descriptions. Any other
  column says plainly that the source publishes no definition, because
  AGENTS.md forbids inferring column meanings.
* Honesty. The three AGENTS.md schema rows whose type disagreed with the data
  now carry the measured type. The collection README template no longer
  claims an "ongoing" temporal extent, a root link one level too shallow, or
  that the WMS-only layers are linked from this catalog.
* Access. Every documented query reads the published URL, so it runs from
  anywhere, not only from a directory that holds the data.
* Organization. Prose uses the grouped collection ids (`cadastru/terenuri`),
  not the flat ids the catalog published before 2026-08-17 (file names are
  unchanged).
* Documentation and maintenance. Each subcatalog README lists its
  collections, every README links its AGENTS.md, and repository paths become
  absolute GitHub URLs, because the published catalog does not contain docs/.
* Visuals. The one style each collection has carries the `default` role.
* Discovery. Collections carry keywords from their subcatalog's theme.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog"
BASE = "https://data.source.coop/nlebovits/moldova-geodata/"
REPO = "https://github.com/nlebovits/moldova-geodata/blob/main/"

GEOMETRY = "Geometry in the source CRS, MOLDREF99 / Moldova TM (EPSG:4026), projected, in metres."
BBOX = ("Per-row bounding box (xmin, ymin, xmax, ymax) in EPSG:4026, the GeoParquet 1.1 "
        "covering column. Filter on it before an exact spatial predicate.")
UNDOCUMENTED = ("Source attribute `{name}` from geodata.gov.md, carried through unchanged. "
                "The source publishes no definition for it.")

# Measured from the published GeoParquet on 2026-12-15 with DuckDB DESCRIBE.
TYPE_FIXES = {
    ("cadastru/cladiri", "codcadastral"): "DOUBLE",
    ("cadastru/cladiri", "nr_constructiei"): "DOUBLE",
    ("corine/clc_2018_aggregate", "id"): "BIGINT",
}

KEYWORDS = {
    "cadastru": ["cadastre", "land parcels", "buildings", "addresses", "administrative units"],
    "caroiaj": ["map grids", "map sheets", "index grids"],
    "corine": ["CORINE", "land cover", "land cover change"],
    "maps": ["topographic map", "base map", "1:50 000"],
    "moldsilva": ["forestry", "state forest fund", "forest management"],
    "primaria-chisinau": ["Chișinău", "historic centre", "urban planning"],
    "rgn": ["geodetic network", "control points", "surveying"],
    "risk": ["flood hazard", "flood depth", "dam breach"],
    "utilities": ["water supply", "sewerage", "utility networks"],
}
COMMON_KEYWORDS = ["Moldova", "geodata.gov.md"]

SECTION = {
    "toc": "## Colecții / Коллекции / Collections",
    "agents": "Ghid pentru agenți / Руководство для агентов / Agent guide",
}

ROW = re.compile(r"^\| `([^`]+)` \| ([^|]+) \| (.*) \|$", re.M)


def load(path: Path) -> dict:
    return json.loads(path.read_text())


def dump(path: Path, doc: dict) -> None:
    path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")


def clean_note(note: str) -> str:
    note = note.replace("**", "").strip()
    return note if note.endswith(".") else note + "."


def old_id(doc: dict) -> str | None:
    """The flat id this collection had before grouping: its data asset key."""
    for key, asset in doc.get("assets", {}).items():
        if "data" in asset.get("roles", []):
            return key
    return None


def describe_columns(doc: dict, agents: str) -> None:
    notes = {m.group(1): m.group(3).strip() for m in ROW.finditer(agents)}
    for col in doc.get("table:columns", []):
        name = col["name"]
        if col.get("description"):
            continue
        if name == "geometry":
            col["description"] = GEOMETRY
        elif name == "bbox":
            col["description"] = BBOX
        elif notes.get(name):
            col["description"] = clean_note(notes[name])
        else:
            col["description"] = UNDOCUMENTED.format(name=name)


def fix_agents_types(cid: str, text: str) -> str:
    for (fid, col), measured in TYPE_FIXES.items():
        if fid != cid:
            continue
        text = re.sub(rf"^(\| `{re.escape(col)}` \| )[^|]+( \|)", rf"\g<1>{measured}\2",
                      text, count=1, flags=re.M)
    return text


def absolute_queries(text: str, coll_dir: str | None) -> str:
    # read_parquet('cadastru/uat2/x.parquet') -> published URL
    text = re.sub(r"read_parquet\('(?!https?://|s3://)([a-z0-9_-]+/[^']+)'\)",
                  lambda m: f"read_parquet('{BASE}{m.group(1)}')", text)
    if coll_dir:
        # gpd.read_parquet("./x.parquet") in a collection README
        text = re.sub(r'read_parquet\("\./([^"]+)"\)',
                      lambda m: f'read_parquet("{BASE}{coll_dir}/{m.group(1)}")', text)
    return text


S3_GLOB = "s3://us-west-2.opendata.source.coop/nlebovits/moldova-geodata/"
SECRET = ("-- A glob needs a bucket listing, which plain HTTPS cannot give. The bucket\n"
          "-- reads anonymously. Its name has dots, so use path-style addressing.\n"
          "CREATE OR REPLACE SECRET moldova (TYPE s3, KEY_ID '', SECRET '',\n"
          "  REGION 'us-west-2', URL_STYLE 'path');\n")


def s3_globs(text: str) -> str:
    """A partition glob over https never expands (PORTO-FMT-064). Use s3."""
    text = re.sub(r"'https://data\.source\.coop/nlebovits/moldova-geodata/'\s*\|\|\s*'([^']*\*[^']*)'",
                  lambda m: f"'{S3_GLOB}{m.group(1)}'", text)
    text = re.sub(r"'https://data\.source\.coop/nlebovits/moldova-geodata/([^']*\*[^']*)'",
                  lambda m: f"'{S3_GLOB}{m.group(1)}'", text)

    def block(m: re.Match) -> str:
        body = m.group(1)
        if S3_GLOB not in body or "CREATE OR REPLACE SECRET moldova" in body:
            return m.group(0)
        if "LOAD httpfs;" not in body:
            body = "INSTALL httpfs; LOAD httpfs;\n" + body
        lines = body.split("\n")
        idx = max(i for i, ln in enumerate(lines) if "LOAD" in ln and "INSTALL" in ln
                  or ln.startswith("INSTALL") or ln.startswith("LOAD"))
        lines[idx + 1:idx + 1] = [SECRET.rstrip("\n")]
        return "```sql\n" + "\n".join(lines) + "```"

    return re.sub(r"```sql\n(.*?)```", block, text, flags=re.S)


def rename_ids(text: str, mapping: dict[str, str]) -> str:
    for old, new in mapping.items():
        text = text.replace(f"`{old}`", f"`{new}`")
    return text


def repo_links(text: str) -> str:
    # Bare repository paths in published prose -> GitHub URLs.
    return re.sub(r"(?<![/\w\[(])`docs/([\w.-]+\.(?:json|md))`",
                  lambda m: f"[`docs/{m.group(1)}`]({REPO}docs/{m.group(1)})", text)


def agents_link(text: str, url: str) -> str:
    if SECTION["agents"] in text:
        return text
    line = f"{SECTION['agents']}: [AGENTS.md]({url})"
    lines = text.split("\n")
    # After the first heading block, before the first H2.
    for i, ln in enumerate(lines):
        if i > 0 and ln.startswith("## "):
            lines[i:i] = [line, ""]
            break
    else:
        lines += ["", line]
    return "\n".join(lines)


def fix_collection_readme(text: str) -> str:
    # docs/layer-union.json was never committed, so the link pointed nowhere.
    text = text.replace(
        "The catalog uses the union of repeated polls; see `docs/layer-union.json`.",
        "The catalog was built from the union of repeated polls.")
    text = text.replace("![features](https://img.shields.io/badge/features-blue)\n\n", "")
    text = text.replace("- **root**: `../catalog.json`", "- **root**: `../../catalog.json`")
    text = text.replace(
        "- **Start**: open\n- **End**: ongoing",
        "The source publishes no vintage for this layer. It was extracted on 2026-08-16.")
    text = re.sub(
        r"WFS is disabled for `midr`, `atlase`, and `rdgeografic`; WCS is disabled "
        r"server-wide\. These layers are linked as live services and are not mirrored\.",
        "WFS is disabled for `midr`, `atlase`, and `rdgeografic`, and WCS is disabled "
        "server-wide, so 147 layers are served only as WMS images and are not in this "
        f"catalog. [`docs/wms-only-layers.json`]({REPO}docs/wms-only-layers.json) lists them.",
        text)
    return text


def fill_schema_table(text: str, columns: list[dict]) -> str:
    desc = {c["name"]: c.get("description", "") for c in columns}

    def row(m: re.Match) -> str:
        name, typ, cur = m.group(1), m.group(2), m.group(3).strip()
        if cur or name not in desc:
            return m.group(0)
        return f"| {name} | {typ} | {desc[name].replace('|', '/')} |"

    return re.sub(r"^\| ([A-Za-z_][\w]*) \| ([^|]+?) \| ([^|]*) \|$", row, text, flags=re.M)


def subcatalog_toc(sub: Path) -> None:
    readme = sub / "README.md"
    text = readme.read_text()
    if SECTION["toc"] in text:
        text = text[: text.index(SECTION["toc"])].rstrip() + "\n"
    rows = ["| Colecție / Коллекция / Collection | Features | Guide |", "|---|---|---|"]
    for link in load(sub / "catalog.json")["links"]:
        if link["rel"] != "child":
            continue
        cpath = (sub / link["href"]).resolve()
        doc = load(cpath)
        rel = cpath.parent.relative_to(CATALOG).as_posix()
        title = doc.get("title:ro") or doc["title"]
        en = doc.get("title:en")
        label = f"{title} / {en}" if en and en != title else title
        n = doc.get("table:row_count")
        count = f"{n:,}".replace(",", " ") if isinstance(n, int) else "partitioned"
        rows.append(f"| [{label}]({BASE}{rel}/README.md) | {count} | "
                    f"[AGENTS.md]({BASE}{rel}/AGENTS.md) |")
    text += "\n" + SECTION["toc"] + "\n\n" + "\n".join(rows) + "\n"
    rel = sub.relative_to(CATALOG).as_posix()
    text = agents_link(text, f"{BASE}{rel}/AGENTS.md")
    readme.write_text(text)


def main() -> None:
    collections = sorted(CATALOG.glob("*/*/collection.json"))
    mapping: dict[str, str] = {}
    docs = {}
    for path in collections:
        doc = load(path)
        docs[path] = doc
        old = old_id(doc)
        if old and old != doc["id"]:
            mapping[old] = doc["id"]

    for path, doc in docs.items():
        cdir = path.parent
        rel = cdir.relative_to(CATALOG).as_posix()
        group = rel.split("/")[0]
        agents_path, readme_path = cdir / "AGENTS.md", cdir / "README.md"

        agents = agents_path.read_text()
        agents = fix_agents_types(doc["id"], agents)
        agents = s3_globs(absolute_queries(agents, rel))
        agents = rename_ids(agents, mapping)
        agents_path.write_text(agents)

        describe_columns(doc, agents)
        for asset in doc.get("assets", {}).values():
            roles = asset.get("roles", [])
            if "style" in roles and "default" not in roles:
                styles = [a for a in doc["assets"].values() if "style" in a.get("roles", [])]
                if len(styles) == 1:
                    roles.append("default")
        kws = COMMON_KEYWORDS + KEYWORDS.get(group, [])
        doc["keywords"] = list(dict.fromkeys((doc.get("keywords") or []) + kws))
        dump(path, doc)

        readme = readme_path.read_text()
        readme = fix_collection_readme(readme)
        readme = fill_schema_table(readme, doc.get("table:columns", []))
        readme = absolute_queries(readme, rel)
        readme = rename_ids(readme, mapping)
        readme = repo_links(readme)
        readme = agents_link(readme, f"{BASE}{rel}/AGENTS.md")
        readme_path.write_text(readme)

    for sub in sorted(p.parent for p in CATALOG.glob("*/catalog.json")):
        subcatalog_toc(sub)
        agents = sub / "AGENTS.md"
        agents.write_text(rename_ids(absolute_queries(agents.read_text(), None), mapping))

    for name in ("README.md", "AGENTS.md", "llms.txt"):
        p = CATALOG / name
        text = rename_ids(s3_globs(absolute_queries(p.read_text(), None)), mapping)
        if name == "README.md":
            text = agents_link(text, f"{BASE}AGENTS.md")
        p.write_text(text)

    print(f"{len(collections)} collections, {len(mapping)} ids mapped")


if __name__ == "__main__":
    main()
