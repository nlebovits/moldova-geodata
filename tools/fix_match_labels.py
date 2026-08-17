#!/usr/bin/env python3
"""Make `match` expressions renderable by coercing their labels to strings.

MapLibre rejects a whole style with HTTP 400 `invalid stylejson` when a `match`
expression mixes label types. Two collections here do: `specia` is a species
code that is a string on almost every row and the integer `0` on the rest, so
the generated palette carries `"AR"` beside `0`.

The browser tolerates it. MapLibre GL Native does not, which is why both
collections rendered nothing at all rather than rendering badly. Neither rashid
nor stac-check looks at paint expressions, so this reaches you as a failed
render and never as a finding.

The repair is the one the renderer asks for: wrap the getter in `to-string`, and
write every label as a string. Coercion can collide — `0` and `"0"` become the
same label — so the first branch wins and the duplicate is dropped, which is
what `match` would have done anyway.

No colour changes. The palette is the publisher's.

Usage:
    python3 tools/fix_match_labels.py --dry-run
    python3 tools/fix_match_labels.py
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def label_text(value) -> str:
    """A label as MapLibre will compare it. 1.0 is written 1, not '1.0'."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def fix_match(expression: list) -> tuple[list, int, int]:
    """Rewrite one match expression. Returns (new, coerced, dropped)."""
    getter, rest, default = expression[1], expression[2:-1], expression[-1]

    if not (isinstance(getter, list) and getter and getter[0] == "to-string"):
        getter = ["to-string", getter]

    out: list = ["match", getter]
    seen: set[str] = set()
    coerced = dropped = 0

    for index in range(0, len(rest) - 1, 2):
        labels, value = rest[index], rest[index + 1]
        group = labels if isinstance(labels, list) else [labels]

        kept = []
        for label in group:
            text = label_text(label)
            if not isinstance(label, str):
                coerced += 1
            if text in seen:
                dropped += 1
                continue
            seen.add(text)
            kept.append(text)

        if not kept:
            continue
        out.extend([kept if len(kept) > 1 else kept[0], value])

    out.append(default)
    return out, coerced, dropped


def walk(node, counters: dict) -> object:
    """Rewrite every match expression anywhere inside a paint or layout value."""
    if isinstance(node, list):
        if node and node[0] == "match" and len(node) >= 4:
            fixed, coerced, dropped = fix_match(node)
            counters["expressions"] += 1
            counters["coerced"] += coerced
            counters["dropped"] += dropped
            return [walk(part, counters) if isinstance(part, list) else part
                    for part in fixed]
        return [walk(part, counters) for part in node]
    if isinstance(node, dict):
        return {key: walk(value, counters) for key, value in node.items()}
    return node


def needs_fix(style: dict) -> bool:
    """True when some match expression mixes label types or carries a float."""
    def scan(node) -> bool:
        if isinstance(node, list):
            if node and node[0] == "match" and len(node) >= 4:
                labels = node[2:-1:2]
                flat = [x for lab in labels
                        for x in (lab if isinstance(lab, list) else [lab])]
                if len({type(x).__name__ for x in flat}) > 1:
                    return True
                if any(isinstance(x, float) for x in flat):
                    return True
            return any(scan(part) for part in node)
        if isinstance(node, dict):
            return any(scan(value) for value in node.values())
        return False

    return scan(style.get("layers", []))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    paths = sorted(REPO.glob("staging/*/*/styles/*.json"))
    paths += sorted(REPO.glob("catalog/*/styles/*.json"))

    changed = 0
    for path in paths:
        style = json.loads(path.read_text())
        if not needs_fix(style):
            continue
        counters = {"expressions": 0, "coerced": 0, "dropped": 0}
        style["layers"] = walk(style.get("layers", []), counters)
        rel = path.relative_to(REPO)
        print(f"  {str(rel):68} {counters['expressions']} expr, "
              f"{counters['coerced']} coerced, {counters['dropped']} dropped")
        if not args.dry_run:
            path.write_text(json.dumps(style, indent=2, ensure_ascii=False) + "\n")
        changed += 1

    print(f"\n{changed} style file(s) {'would be ' if args.dry_run else ''}rewritten")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
