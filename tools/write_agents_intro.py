#!/usr/bin/env python3
"""Write a Romanian-first identity block in each collection agent guide.

The identity comes from collection metadata. Detailed schema notes and queries
remain in technical English. Run this after `write_agents.py`. Repeated runs are
idempotent.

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

HEADING = "## Despre date / О данных / About the data"
LANGS = ("ro", "ru", "en")
LABELS = {"ro": "**RO.**", "ru": "**RU.**", "en": "**EN.**"}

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


def build(doc: dict) -> str:
    parts = [HEADING, ""]
    for lang in LANGS:
        pieces = [LABELS[lang], (doc.get(f"description:{lang}") or "").strip()]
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
    pattern = re.compile(r"^## (?:Ce este|Despre date)[^\n]*\n(?:(?!^## ).*\n?)*", re.MULTILINE)
    return pattern.sub("", rest)


def rewrite(path: Path, doc: dict, dry_run: bool) -> bool:
    title, lead, rest = split_guide(path.read_text())
    rest = drop_old(rest).lstrip("\n")
    block = build(doc).rstrip()

    parts = [title, "", block] if title else [block]
    if lead:
        parts.extend(["", lead])
    if rest:
        parts.extend(["", rest])
    new = "\n".join(parts)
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
    for path in sorted(CATALOG.glob("*/*/AGENTS.md")):
        doc = json.loads((path.parent / "collection.json").read_text())
        missing = [lang for lang in LANGS if not doc.get(f"description:{lang}")]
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
