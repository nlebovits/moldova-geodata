#!/usr/bin/env python3
"""Give every AGENTS.md a trilingual identity block.

The agent guides were written in English throughout. That is defensible for the
SQL and the schema tables, which are column names and code, but not for the
paragraph that says what the collection *is* — a Russian or Romanian speaker
reading this catalog should be able to learn that much in their own language,
in the same place, in every collection.

So the identity is translated and the machinery is not. What goes in three
languages is the description and the coordinate-system warning, which is the one
fact that silently breaks queries here: a WGS84 envelope tests against
MOLDREF99 metres and matches nothing without raising an error. What stays in
English is everything below the first section — the queries, the column notes,
and the per-collection prose, which is bespoke and would have to be invented
rather than translated.

The block says so, in all three languages, rather than leaving a reader to
discover it.

Run after `write_agents.py`. Running it twice replaces its own block rather than
stacking a second copy.

Usage:
    python3 tools/write_agents_intro.py --dry-run
    python3 tools/write_agents_intro.py
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CATALOG = REPO / "catalog"

HEADING = "## Ce este / Что это / What this is"
LANGS = ("ro", "ru", "en")
LABELS = {"ro": "**RO.**", "ru": "**RU.**", "en": "**EN.**"}

# The CRS trap, in three languages. Formulaic on purpose: every collection here
# carries the same projected metric CRS, so the warning is one sentence that
# only has to be right once.
#
# It states the consequence and not the coordinate system, because every
# description already names EPSG:4026 and repeating it read as a stutter. What
# the description does not say is what goes wrong, and that is the part worth
# three languages.
CRS_NOTE = {
    "ro": ("Fiind proiectate în metri, `ST_Area` întoarce metri pătrați, iar un "
           "predicat spațial scris pentru un dreptunghi WGS84 nu va găsi nimic "
           "și nu va semnala nicio eroare."),
    "ru": ("Поскольку координаты проекционные и заданы в метрах, `ST_Area` "
           "возвращает квадратные метры, а пространственный предикат, записанный "
           "для прямоугольника в WGS84, не найдёт ничего и не выдаст ошибки."),
    "en": ("Being projected in metres, `ST_Area` returns square metres, and a "
           "spatial predicate written against a WGS84 envelope will match "
           "nothing without raising an error."),
}

LANGUAGE_OF_THE_REST = {
    "ro": "Secțiunile de mai jos — interogări, schemă, note — sunt în engleză.",
    "ru": "Разделы ниже — запросы, схема, примечания — на английском языке.",
    "en": "The sections below — queries, schema, notes — are in English.",
}

# These carry no data, so the CRS warning would be false.
NO_DATA_PREFIX = "wms_"


def wrap(text: str, width: int = 78) -> str:
    words, lines, current = text.split(), [], ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if len(candidate) > width and current:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return "\n".join(lines)


def build(doc: dict, with_crs: bool) -> str:
    parts = [HEADING, ""]
    for lang in LANGS:
        pieces = [LABELS[lang], (doc.get(f"description:{lang}") or "").strip()]
        if with_crs:
            pieces.append(CRS_NOTE[lang])
        pieces.append(LANGUAGE_OF_THE_REST[lang])
        parts.extend([wrap(" ".join(p for p in pieces if p)), ""])
    return "\n".join(parts)


def split_guide(text: str) -> tuple[str, str, str]:
    """Title line, the lead paragraph region, and the rest from the first `##`."""
    lines = text.split("\n")
    title = lines[0] if lines and lines[0].startswith("# ") else ""
    body = lines[1:] if title else lines
    index = 0
    while index < len(body) and not body[index].startswith("## "):
        index += 1
    return title, "\n".join(body[:index]).strip(), "\n".join(body[index:])


def drop_old(rest: str) -> str:
    pattern = re.compile(r"^## Ce este[^\n]*\n(?:(?!^## ).*\n?)*", re.MULTILINE)
    return pattern.sub("", rest, count=1)


def rewrite(path: Path, doc: dict, dry_run: bool) -> bool:
    title, lead, rest = split_guide(path.read_text())
    rest = drop_old(rest).lstrip("\n")
    block = build(doc, with_crs=not path.parent.name.startswith(NO_DATA_PREFIX))

    parts = [title, ""] if title else []
    if lead:
        parts.extend([lead, "", ""])
    new = "\n".join(parts) + block + ("\n" + rest if rest else "")
    if not new.endswith("\n"):
        new += "\n"
    if new == path.read_text():
        return False
    if not dry_run:
        path.write_text(new)
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    changed = skipped = 0
    for path in sorted(CATALOG.glob("*/AGENTS.md")):
        doc = json.loads((path.parent / "collection.json").read_text())
        missing = [l for l in LANGS if not doc.get(f"description:{l}")]
        if missing:
            print(f"  SKIP {path.parent.name}: no description:{', '.join(missing)}")
            skipped += 1
            continue
        if rewrite(path, doc, args.dry_run):
            changed += 1

    verb = "would be rewritten" if args.dry_run else "rewritten"
    print(f"\n{changed} AGENTS.md {verb}, {skipped} skipped")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
