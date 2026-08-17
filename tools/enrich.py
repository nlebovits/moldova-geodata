#!/usr/bin/env python3
"""Fill each collection's metadata from the source and from the data itself.

Two rules govern everything written here.

The canonical `title` and `description` stay in the source's own language.
The `maps` workspace publishes English titles and every other workspace
publishes Romanian, so the canonical language varies by collection. That is the
source's inconsistency, not this catalog's, and flattening it would destroy
information.

Every sentence is either attested or measured. Attested facts come from the
WFS capabilities document or the extraction report: the layer title, the
endpoint, the extraction date. Measured facts are read out of the GeoParquet:
feature count, geometry type, column names. Nothing is inferred. Where the
source publishes a coded column without a code list, the gap is recorded in
`known_issues` rather than guessed at.

Romanian and Russian equivalents come from `docs/terms.json`, which is
reviewable and correctable by pull request. Translations are derived content
and every collection's `processing_notes` says so.

Usage:
    python3 tools/enrich.py                # enrich everything in staging/
    python3 tools/enrich.py --dry-run
"""

from __future__ import annotations

import argparse
import json
import re
import urllib.parse
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
STAGING = REPO / "staging"
TERMS = json.loads((REPO / "docs" / "terms.json").read_text())

PORTOLAN_SCHEMA = "https://schemas.portolan-sdi.org/portolan/v0.1.1/schema.json"
LANGUAGE_SCHEMA = "https://stac-extensions.github.io/language/v1.0.0/schema.json"
LANGUAGE_NAMES = {
    "ro": {"code": "ro", "name": "Română"},
    "ru": {"code": "ru", "name": "Русский"},
    "en": {"code": "en", "name": "English"},
}

# The run that produced this catalog. A mirror has to say when it last synced.
SYNCED_AT = "2026-08-16T00:00:00Z"

CONTACT = {"name": "Nissim Lebovits", "email": "nlebovits@pm.me"}
LICENSE = "CC-BY-4.0"
ATTRIBUTION = (
    "Agenția Geodezie, Cartografie și Cadastru (AGCC); "
    "operator tehnic Î.S. INGEOCAD"
)

GEOMETRY_WORDS = {
    "point": {"ro": "puncte", "ru": "точек", "en": "points"},
    "multipoint": {"ro": "puncte", "ru": "точек", "en": "points"},
    "linestring": {"ro": "linii", "ru": "линий", "en": "lines"},
    "multilinestring": {"ro": "linii", "ru": "линий", "en": "lines"},
    "polygon": {"ro": "poligoane", "ru": "полигонов", "en": "polygons"},
    "multipolygon": {"ro": "poligoane", "ru": "полигонов", "en": "polygons"},
    "geometry": {"ro": "entități", "ru": "объектов", "en": "features"},
}
UNKNOWN_GEOMETRY = {"ro": "entități", "ru": "объектов", "en": "features"}


def group_digits(value: int) -> str:
    """12345 -> '12 345'. A thin space reads the same in all three languages."""
    return f"{value:,}".replace(",", " ")


# Collections assembled outside `portolan extract`, whose via link is a bare
# workspace endpoint with no typename to read a layer off. Without an entry here
# they are skipped silently and ship with a slug for a title.
#
# `terenuri` is the case that proved it: 5.2M parcels went out titled "Cadastru
# Data Terenuri" with no trilingual fields at all, because the tiled fetch that
# built it never wrote the `.portolan/` directory the extractor would have. The
# titles below are attested — they are the Title elements of the workspace's own
# WFS 2.0.0 GetCapabilities, re-fetched 2026-08-17.
#
# The merged base map and the WMS reference collections also lack a typename.
# They are deliberately absent here: both carry hand-written trilingual metadata
# from their own generators, and enrich.py would overwrite it with a formula.
SOURCE_OVERRIDES = {
    "cadastru_data_terenuri": ("cadastru_data:terenuri", "Terenuri (parcele cadastrale)"),
}


def source_layer(collection_dir: Path) -> str | None:
    """The `workspace:layer` this collection came from, read from the via link."""
    override = SOURCE_OVERRIDES.get(collection_dir.name)
    if override:
        return override[0]
    doc = json.loads((collection_dir / "collection.json").read_text())
    for link in doc.get("links", []):
        if link.get("rel") != "via":
            continue
        params = urllib.parse.parse_qs(urllib.parse.urlparse(link["href"]).query)
        for key in ("typename", "typeNames", "typenames"):
            if key in params:
                return params[key][0]
    return None


def translate_title(source_title: str, layer: str) -> dict[str, str]:
    """Romanian, Russian, and English forms of a source title.

    Formulaic base-map titles are composed from the prefix and term tables so a
    term is corrected once rather than in ninety places. Everything else is
    looked up whole. A title with no entry falls back to the source string in
    all three languages, which is visibly untranslated rather than invented.
    """
    leaf = layer.split(":")[-1]

    whole = TERMS["titles"].get(source_title)
    if whole:
        return {k: v for k, v in whole.items() if k != "_about"}

    slug = TERMS["slug_titles"].get(leaf) or TERMS["slug_titles"].get(source_title)
    if slug:
        return {k: v for k, v in slug.items() if k != "_about"}

    for prefix, forms in TERMS["prefixes"].items():
        marker = f"{prefix}: "
        if not source_title.startswith(marker):
            continue
        rest = source_title[len(marker) :]

        qualifier = None
        match = re.match(r"^(.*?)\s*\(([^)]+)\)$", rest)
        if match:
            rest, qualifier = match.group(1), match.group(2)

        term = TERMS["terms"].get(rest)
        if term is None:
            break

        out = {}
        for lang in ("ro", "ru"):
            text = f"{forms[lang]}: {term[lang]}"
            if qualifier:
                q = TERMS["qualifiers"].get(qualifier, {}).get(lang, qualifier)
                text = f"{text} ({q})"
            out[lang] = text
        out["en"] = source_title
        return out

    return {"ro": source_title, "ru": source_title, "en": source_title}


def measure(collection_dir: Path) -> dict:
    """Feature count, geometry type, and columns, read from the collection.json.

    The extractor already wrote these from the data. Reading them back beats
    re-opening the Parquet, and keeps this honest: what ships is what was
    measured at extraction time.
    """
    doc = json.loads((collection_dir / "collection.json").read_text())
    out: dict = {"columns": [c.get("name") for c in doc.get("table:columns", [])]}

    # The extractor writes these at the top level, not under summaries.
    for key in ("table:row_count", "geoparquet:geometry_type", "proj:epsg"):
        if key in doc:
            out[key] = doc[key]

    if "table:row_count" not in out:
        report = collection_dir.parent / ".portolan" / "extraction-report.json"
        if report.exists():
            layer = source_layer(collection_dir)
            for entry in json.loads(report.read_text()).get("layers", []):
                if entry.get("name") == layer:
                    out["table:row_count"] = entry.get("features")

    return out


def extraction_date(collection_dir: Path) -> str:
    report = collection_dir.parent / ".portolan" / "extraction-report.json"
    if report.exists():
        stamp = json.loads(report.read_text()).get("extraction_date", "")
        return stamp.split("T")[0] if stamp else ""
    return ""


def describe(titles: dict[str, str], facts: dict, layer: str, date: str) -> dict[str, str]:
    """One sentence of identity plus one of measurement, per language.

    Deliberately formulaic. Every clause is traceable: the title is the
    source's, the counts are the extractor's, the endpoint and date are the
    run's.
    """
    count = facts.get("table:row_count")
    geom = (facts.get("geoparquet:geometry_type") or "").lower()
    words = GEOMETRY_WORDS.get(geom, UNKNOWN_GEOMETRY)

    workspace = layer.split(":")[0]
    out = {}

    if count:
        n = group_digits(count)
        out["ro"] = (
            f"{titles['ro']}. Conține {n} {words['ro']} extrase din spațiul de lucru "
            f"`{workspace}` al serverului geodata.gov.md prin WFS 2.0.0 la data de {date}. "
            f"Coordonatele sunt păstrate în sistemul sursă MOLDREF99 / Moldova TM (EPSG:4026)."
        )
        out["ru"] = (
            f"{titles['ru']}. Содержит {n} {words['ru']}, извлечённых из рабочего "
            f"пространства `{workspace}` сервера geodata.gov.md через WFS 2.0.0 от {date}. "
            f"Координаты сохранены в исходной системе MOLDREF99 / Moldova TM (EPSG:4026)."
        )
        out["en"] = (
            f"{titles['en']}. Holds {n} {words['en']} extracted from the "
            f"`{workspace}` workspace of geodata.gov.md over WFS 2.0.0 on {date}. "
            f"Coordinates are kept in the source system, MOLDREF99 / Moldova TM (EPSG:4026)."
        )
    else:
        out["ro"] = f"{titles['ro']}. Extras din spațiul de lucru `{workspace}` prin WFS 2.0.0 la {date}."
        out["ru"] = f"{titles['ru']}. Извлечено из рабочего пространства `{workspace}` через WFS 2.0.0 {date}."
        out["en"] = f"{titles['en']}. Extracted from the `{workspace}` workspace over WFS 2.0.0 on {date}."

    return out


def processing_notes(layer: str, date: str) -> str:
    return (
        f"Extracted from the workspace-scoped WFS 2.0.0 endpoint for `{layer}` on {date}. "
        "The global WFS endpoint at /geoserver/ows reports \"Service WFS is disabled\"; only "
        "workspace-scoped endpoints respond. Coordinates are kept in the source CRS, "
        "MOLDREF99 / Moldova TM (EPSG:4026), and reprojected to Web Mercator only in the "
        "PMTiles. The service declares Fees: NONE and AccessConstraints: NONE and publishes "
        "no license text, so CC-BY-4.0 is asserted by this mirror rather than by AGCC. "
        "Romanian is authoritative: the Russian and English strings are translations by the "
        "catalog maintainer, built from the term table in docs/terms.json."
    )


KNOWN_ISSUES = (
    "The geodata.gov.md GeoServer answers from several backends whose configurations "
    "disagree, so a single GetCapabilities request is a sample rather than an inventory. "
    "The layer list published here is the union of repeated polls; see docs/layer-union.json. "
    "The service publishes no code lists for its coded columns, so any column whose values "
    "are codes is carried through undecoded rather than guessed at. WFS is disabled for the "
    "midr, atlase, and rdgeografic workspaces and WCS is disabled server-wide, so those "
    "layers are linked as live services rather than mirrored."
)


def enrich(collection_dir: Path, dry_run: bool) -> bool:
    layer = source_layer(collection_dir)
    if layer is None:
        print(f"SKIP {collection_dir.name}: no via link")
        return False

    collection_path = collection_dir / "collection.json"
    doc = json.loads(collection_path.read_text())
    override = SOURCE_OVERRIDES.get(collection_dir.name)
    # A collection built outside the extractor has the slug for a title, which
    # matches nothing in terms.json and would translate to itself three times.
    source_title = override[1] if override else doc.get("title", "")
    if override:
        doc["title"] = source_title

    titles = translate_title(source_title, layer)
    facts = measure(collection_dir)
    date = extraction_date(collection_dir)
    descriptions = describe(titles, facts, layer, date)

    if dry_run:
        print(f"{collection_dir.name}\n    ro: {titles['ro']}\n    ru: {titles['ru']}\n    en: {titles['en']}")
        return True

    extensions = doc.setdefault("stac_extensions", [])
    for uri in (PORTOLAN_SCHEMA, LANGUAGE_SCHEMA):
        if uri not in extensions:
            extensions.append(uri)

    # A mirror has to say when it last synced, or a reader cannot tell how far
    # it has drifted from the live service.
    doc["updated"] = SYNCED_AT

    for lang in ("ro", "ru", "en"):
        doc[f"title:{lang}"] = titles[lang]
        doc[f"description:{lang}"] = descriptions[lang]

    # The canonical description carries the source's own language, matching the
    # canonical title rather than a fixed choice of Romanian.
    canonical = "en" if layer.startswith("maps:") else "ro"
    doc["description"] = descriptions[canonical]
    # The Language Extension requires `language`: the language this metadata is
    # written in. `languages` alone does not satisfy it, and declaring the
    # extension without it makes every document fail schema validation.
    doc["language"] = LANGUAGE_NAMES[canonical]
    doc["languages"] = [
        {"code": "ro", "name": "Română"},
        {"code": "ru", "name": "Русский"},
        {"code": "en", "name": "English"},
    ]
    collection_path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")

    meta_path = collection_dir / ".portolan" / "metadata.yaml"
    meta = yaml.safe_load(meta_path.read_text()) if meta_path.exists() else {}
    meta = meta or {}
    meta["contact"] = dict(CONTACT)
    meta["license"] = LICENSE
    meta["attribution"] = ATTRIBUTION
    meta["description"] = descriptions[canonical]
    meta["processing_notes"] = processing_notes(layer, date)
    meta["known_issues"] = KNOWN_ISSUES
    meta_path.parent.mkdir(exist_ok=True)
    meta_path.write_text(yaml.safe_dump(meta, allow_unicode=True, sort_keys=False))

    print(f"OK   {collection_dir.name}")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    collections = sorted(
        p.parent for p in STAGING.rglob("collection.json") if ".portolan" not in p.parts
    )
    if not collections:
        print("no collections under staging/")
        return 1

    done = sum(enrich(c, args.dry_run) for c in collections)
    print(f"\n{done}/{len(collections)} collection(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
