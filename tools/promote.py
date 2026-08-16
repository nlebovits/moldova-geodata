#!/usr/bin/env python3
"""Move extracted collection metadata into `catalog/`, leaving the data behind.

`portolan extract` writes a self-contained catalog under `staging/`: metadata
and data side by side, with relative asset hrefs. This repository splits those
apart. Metadata goes into `catalog/` and is published by `tools/publish.py`;
data stays in `staging/` and is published by `tools/upload_data.py`.

Both land under the same bucket prefix, so the relative hrefs the extractor
wrote keep resolving. Nothing has to be rewritten.

What this adds on the way through:

* `providers`, with AGCC as producer and Source Cooperative as host, which is
  what marks the catalog as a mirror rather than an official publication.
* `child` links on the root catalog, one per collection.
* The catalog's license and attribution, which `extract wfs` cannot set
  because that subcommand has no `--license` flag.

Usage:
    python3 tools/promote.py                # promote everything in staging/
    python3 tools/promote.py --dry-run
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
STAGING = REPO / "staging"
CATALOG = REPO / "catalog"

# Copied into catalog/. Everything else in a collection directory stays put.
METADATA_NAMES = {"collection.json", "AGENTS.md", "README.md"}
METADATA_DIRS = {"styles", "legends", "sources"}

# Extractor bookkeeping that belongs to `portolan push`, which this catalog
# does not use. Carrying it into git would imply a publisher that is not here.
EXCLUDE_NAMES = {"versions.json"}

LICENSE = "CC-BY-4.0"

PROVIDERS = [
    {
        "name": "Agenția Geodezie, Cartografie și Cadastru (AGCC)",
        "description": (
            "Autoritatea națională pentru geodezie, cartografie și cadastru. "
            "Operator tehnic: Î.S. INGEOCAD."
        ),
        "roles": ["producer", "licensor"],
        "url": "https://geodata.gov.md/",
    },
    {
        "name": "Source Cooperative",
        "roles": ["host"],
        "url": "https://source.coop/nlebovits/moldova-geodata",
    },
]


def promote_collection(src: Path, dst: Path, dry_run: bool) -> None:
    """Copy one collection's metadata, dropping data files and push state."""
    if dry_run:
        print(f"WOULD PROMOTE {src.name}")
        return

    dst.mkdir(parents=True, exist_ok=True)

    for name in METADATA_NAMES:
        candidate = src / name
        if candidate.exists():
            shutil.copy2(candidate, dst / name)

    for dirname in METADATA_DIRS:
        candidate = src / dirname
        if candidate.is_dir():
            target = dst / dirname
            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(candidate, target)

    for name in EXCLUDE_NAMES:
        stale = dst / name
        if stale.exists():
            stale.unlink()

    doc = json.loads((dst / "collection.json").read_text())
    doc["providers"] = PROVIDERS
    doc["license"] = LICENSE
    (dst / "collection.json").write_text(
        json.dumps(doc, indent=2, ensure_ascii=False) + "\n"
    )
    print(f"PROMOTED {src.name}")


def rewrite_child_links(collection_ids: list[str], dry_run: bool) -> None:
    """Replace the root catalog's child links with exactly these collections."""
    path = CATALOG / "catalog.json"
    doc = json.loads(path.read_text())
    kept = [link for link in doc["links"] if link.get("rel") != "child"]

    for collection_id in sorted(collection_ids):
        collection_path = CATALOG / collection_id / "collection.json"
        title = json.loads(collection_path.read_text())["title"] if collection_path.exists() else collection_id
        kept.append(
            {
                "rel": "child",
                "href": f"./{collection_id}/collection.json",
                "type": "application/json",
                "title": title,
            }
        )

    doc["links"] = kept
    if dry_run:
        print(f"WOULD WRITE {len(collection_ids)} child links")
        return
    path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {len(collection_ids)} child links")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    sources = sorted(
        p.parent
        for p in STAGING.rglob("collection.json")
        if ".portolan" not in p.parts
    )
    if not sources:
        print("nothing to promote: no collection.json under staging/")
        return 1

    ids = []
    for src in sources:
        ids.append(src.name)
        promote_collection(src, CATALOG / src.name, args.dry_run)

    rewrite_child_links(ids, args.dry_run)
    print(f"\n{len(ids)} collection(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
