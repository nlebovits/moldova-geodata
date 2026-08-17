#!/usr/bin/env python3
"""Check Romanian-first documentation and translated factual values."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog"
errors: list[str] = []
collections = sorted(CATALOG.glob("*/collection.json"))


def compact_numbers(text: str) -> str:
    return re.sub(r"[\s,._\u202f]", "", text)


if len(collections) != 75:
    errors.append(f"expected 75 collections, found {len(collections)}")

for path in collections:
    doc = json.loads(path.read_text())
    name = path.parent.name
    for lang in ("ro", "ru", "en"):
        for field in ("title", "description"):
            key = f"{field}:{lang}"
            if not doc.get(key):
                errors.append(f"{name}: missing {key}")

    numbers = {
        lang: re.findall(r"\d+", doc.get(f"description:{lang}", ""))
        for lang in ("ro", "ru", "en")
    }
    if not numbers["ro"] == numbers["ru"] == numbers["en"]:
        errors.append(f"{name}: translated descriptions contain different numeric facts")

    expected = doc.get("table:row_count")
    if expected is None and name.startswith("wms_"):
        expected = sum(link.get("rel") == "item" for link in doc.get("links", []))
    if expected is not None:
        for lang in ("ro", "ru", "en"):
            text = compact_numbers(doc.get(f"description:{lang}", ""))
            if str(expected) not in text:
                errors.append(f"{name}: description:{lang} omits count {expected}")

    for filename in ("README.md", "AGENTS.md"):
        guide = path.parent / filename
        if not guide.is_file():
            errors.append(f"{name}: missing {filename}")
            continue
        text = guide.read_text()
        heading = "## Despre date / О данных / About the data"
        count = text.count(heading)
        if count != 1:
            errors.append(f"{name}/{filename}: expected one Romanian-first heading, found {count}")
            continue
        positions = [text.find(label, text.find(heading)) for label in ("**RO.**", "**RU.**", "**EN.**")]
        if any(pos < 0 for pos in positions) or positions != sorted(positions):
            errors.append(f"{name}/{filename}: language blocks are not RO, RU, EN")

if errors:
    print("\n".join(f"error  {message}" for message in errors))
    raise SystemExit(1)
print(f"ok  {len(collections)} collections use Romanian-first documentation")
