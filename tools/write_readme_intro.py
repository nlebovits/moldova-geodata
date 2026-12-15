#!/usr/bin/env python3
"""Write a Romanian-first identity block in each collection README.

`portolan readme` uses the canonical description. This catalog also publishes
Romanian, Russian, and English descriptions. This tool writes them in that
order and keeps the generated badges. It owns the region before the first
generated section and is idempotent.

Run it after a collection-scoped `portolan readme` command.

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

HEADING = "## Despre date / О данных / About the data"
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
        r"^## (?:Ce este aici|Despre date)[^\n]*\n(?:(?!^## ).*\n?)*", re.MULTILINE
    )
    return pattern.sub("", rest)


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
    for path in sorted(CATALOG.glob("*/*/README.md")):
        doc = json.loads((path.parent / "collection.json").read_text())
        missing = [f"description:{lang}" for lang in LANGS if not doc.get(f"description:{lang}")]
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
