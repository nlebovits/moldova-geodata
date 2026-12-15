#!/usr/bin/env python3
"""Recompute `file:size` and `file:checksum` for every local asset in catalog/.

`promote.py` fills these in when they are missing, which is right for a fresh
collection and wrong for an edited one: it leaves a stale digest in place
because the field is already there. Rewriting a README then makes the catalog
declare a checksum for bytes that no longer exist, and rashid fails it under
PTL-DAT-001 and PTL-DAT-002 — as it did for `cadastru_data_cladiri` and
`cadastru_data_terenuri` after their documentation was translated.

This recomputes rather than fills, so it is the step that belongs after any tool
that edits a file the catalog has already described. It also reaches item
documents, which `promote.py` never touches, so the WMS item thumbnails get
their size and digest here too.

Remote assets are skipped. The `preview` assets on WMS items are live GetMap
URLs whose bytes are rendered per request and differ between calls; declaring a
checksum for them would assert something untrue.

Usage:
    python3 tools/refresh_asset_digests.py --dry-run
    python3 tools/refresh_asset_digests.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CATALOG = REPO / "catalog"

# Multihash sha2-256: 0x12 for the algorithm, 0x20 for the 32-byte length.
MULTIHASH_SHA256_PREFIX = "1220"


def digest_of(path: Path) -> str:
    sha = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            sha.update(chunk)
    return MULTIHASH_SHA256_PREFIX + sha.hexdigest()


def refresh(doc_path: Path) -> int:
    doc = json.loads(doc_path.read_text())
    changed = 0

    for name, asset in (doc.get("assets") or {}).items():
        href = asset.get("href", "")
        if not href.startswith("./"):
            continue
        target = doc_path.parent / href[2:]
        if not target.is_file():
            continue

        size = target.stat().st_size
        checksum = digest_of(target)
        if asset.get("file:size") != size or asset.get("file:checksum") != checksum:
            asset["file:size"] = size
            asset["file:checksum"] = checksum
            changed += 1

    if changed:
        doc_path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
    return changed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    documents = sorted(CATALOG.glob("*/*/collection.json"))
    documents += sorted(CATALOG.glob("*/*/items/*.json"))

    total = files = 0
    for path in documents:
        if args.dry_run:
            before = path.read_text()
            count = refresh(path)
            if count:
                path.write_text(before)
        else:
            count = refresh(path)
        if count:
            files += 1
            total += count
            print(f"  {path.relative_to(CATALOG)}: {count} asset(s)")

    verb = "would be updated" if args.dry_run else "updated"
    print(f"\n{total} asset(s) in {files} document(s) {verb}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
