#!/usr/bin/env python3
"""Replace each README's opening with a trilingual one.

`portolan readme` writes a good README in exactly one language. It takes the
collection's canonical `description`, which for this catalog is Romanian almost
everywhere, and drops it under an English heading. The result reads as a
Romanian catalog with English furniture, and a Russian speaker gets nothing at
all — even though `description:ru` has been sitting in the collection.json since
`enrich.py` ran.

This owns the region between the title and the first section: the heading, the
badges the generator emits, and one paragraph per language. Everything below the
first `##` is left alone, because that is the schema table, the file list and
the hand-written prose, and none of it is language-specific enough to triple.

Run it after `portolan readme`, which overwrites READMEs wholesale. Running it
twice is safe: it recognises and replaces its own output rather than stacking a
second copy.

Usage:
    python3 tools/write_readme_intro.py --dry-run
    python3 tools/write_readme_intro.py
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CATALOG = REPO / "catalog"

HEADING = "## Ce este aici / Что здесь / What is here"
LANGS = ("ro", "ru", "en")
LABELS = {"ro": "**RO.**", "ru": "**RU.**", "en": "**EN.**"}


def joined_title(doc: dict) -> str:
    """`Romanian / Russian / English`, collapsed when the forms coincide.

    Several titles are proper nouns that do not translate — "Corine Land Cover
    2023" is the same string three times — and repeating them would suggest a
    distinction the data does not make.
    """
    seen: list[str] = []
    for lang in LANGS:
        value = (doc.get(f"title:{lang}") or "").strip()
        if value and value not in seen:
            seen.append(value)
    return " / ".join(seen) if seen else (doc.get("title") or doc["id"])


def wrap(label: str, text: str, width: int = 78) -> str:
    """One paragraph, wrapped, with the label glued to the first word."""
    words = f"{label} {text}".split()
    lines: list[str] = []
    current = ""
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


def split_readme(text: str) -> tuple[str, list[str], str]:
    """Title line, badge lines, and everything from the first section onward."""
    lines = text.split("\n")
    title = lines[0] if lines and lines[0].startswith("# ") else ""
    body = lines[1:] if title else lines

    badges: list[str] = []
    index = 0
    while index < len(body):
        line = body[index].strip()
        if line.startswith("## "):
            break
        if line.startswith("!["):
            badges.append(body[index])
        index += 1

    return title, badges, "\n".join(body[index:])


def drop_old_intro(rest: str) -> str:
    """Remove a previous trilingual section so re-runs do not stack copies."""
    pattern = re.compile(
        r"^## Ce este aici[^\n]*\n(?:(?!^## ).*\n?)*", re.MULTILINE
    )
    return pattern.sub("", rest, count=1)


def build(doc: dict, badges: list[str]) -> str:
    parts = [f"# {joined_title(doc)}", ""]
    if badges:
        parts.extend([" ".join(b.strip() for b in badges), ""])
    parts.extend([HEADING, ""])
    for lang in LANGS:
        text = (doc.get(f"description:{lang}") or "").strip()
        if not text:
            continue
        parts.extend([wrap(LABELS[lang], text), ""])
    return "\n".join(parts)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    changed = skipped = 0
    for path in sorted(CATALOG.glob("*/README.md")):
        doc = json.loads((path.parent / "collection.json").read_text())
        missing = [f"description:{l}" for l in LANGS if not doc.get(f"description:{l}")]
        if missing:
            print(f"  SKIP {path.parent.name}: missing {', '.join(missing)}")
            skipped += 1
            continue

        title, badges, rest = split_readme(path.read_text())
        rest = drop_old_intro(rest).lstrip("\n")
        new = build(doc, badges) + ("\n" + rest if rest else "")
        if not new.endswith("\n"):
            new += "\n"

        if new == path.read_text():
            continue
        if not args.dry_run:
            path.write_text(new)
        changed += 1

    verb = "would be rewritten" if args.dry_run else "rewritten"
    print(f"\n{changed} README(s) {verb}, {skipped} skipped")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
