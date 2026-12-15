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
import hashlib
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


# sha2-256 in multihash: code 0x12, digest length 0x20.
MULTIHASH_SHA256_PREFIX = "1220"

# Staging directories that hold work in progress rather than finished
# collections. `maps_parts` is the per-layer scratch the base map merges from,
# and `cadastru_big` is where a large layer lands before being moved across.
# Scratch that holds work in progress rather than finished collections.
# maps_merged is deliberately NOT here: it holds the merged base map, which is
# a finished collection and must promote like any other.
NOT_A_WORKSPACE = {"maps_parts", "cadastru_big", "tiles", "by_raion", "parcels_tiles"}


def _excluded(path: Path) -> bool:
    relative = path.relative_to(STAGING)
    return bool(relative.parts) and relative.parts[0] in NOT_A_WORKSPACE


def normalize_assets(doc: dict, src: Path) -> None:
    """Rewrite checksums as multihash and fill in missing sizes.

    The extractor writes `file:checksum` as `sha256:<hex>`, which rashid
    rejects under PTL-AST-004: the field is multihash-encoded, so a sha2-256
    digest carries the `1220` prefix rather than an algorithm name. The digest
    itself is the same, so this is a re-encoding and not a recomputation.

    `file:size` is filled from the staged file where the extractor left it
    unset, which clears the PTL-AST-003 warning without trusting a number
    nobody measured.
    """
    for asset in doc.get("assets", {}).values():
        checksum = asset.get("file:checksum")
        if isinstance(checksum, str) and checksum.startswith("sha256:"):
            asset["file:checksum"] = MULTIHASH_SHA256_PREFIX + checksum.split(":", 1)[1]

        href = asset.get("href", "")
        if not href.startswith("./"):
            continue
        candidate = src / href[2:]
        if not candidate.is_file():
            continue
        if "file:size" not in asset:
            asset["file:size"] = candidate.stat().st_size
        # Multihash sha2-256: 0x12 code, 0x20 length, then the digest.
        if "file:checksum" not in asset:
            digest = hashlib.sha256()
            with candidate.open("rb") as handle:
                for chunk in iter(lambda: handle.read(1 << 20), b""):
                    digest.update(chunk)
            asset["file:checksum"] = MULTIHASH_SHA256_PREFIX + digest.hexdigest()


PORTOLAN_SCHEMA = "https://schemas.portolan-sdi.org/portolan/v0.1.1/schema.json"
SYNCED_AT = "2026-08-16T00:00:00Z"

# Collection id prefix to the workspace it came from, for rebuilding a via link.
WORKSPACES = (
    "cadastru_data", "maps", "corine", "moldsilva", "risk", "rgn",
    "utilities", "caroiaj", "primaria_chisinau",
)


def ensure_provenance(doc: dict, collection_id: str) -> None:
    """Guarantee the three things a mirror must state about itself.

    Some collection.json files are regenerated during the build and come back
    without the Portolan schema URI, the sync timestamp, or the `via` link to
    the source. cadastru_data_terenuri lost all three that way. They are
    restored here rather than in the tool that happened to drop them, because
    promotion is the one step every collection passes through.
    """
    extensions = doc.setdefault("stac_extensions", [])
    if PORTOLAN_SCHEMA not in extensions:
        extensions.insert(0, PORTOLAN_SCHEMA)

    doc.setdefault("updated", SYNCED_AT)

    if not any(link.get("rel") == "via" for link in doc.get("links", [])):
        workspace = next(
            (w for w in WORKSPACES if collection_id.startswith(w + "_")), None
        )
        doc.setdefault("links", []).append(
            {
                "rel": "via",
                "href": (
                    f"https://geodata.gov.md/geoserver/{workspace}/wfs"
                    if workspace
                    else "https://geodata.gov.md/"
                ),
                "type": "text/html",
                "title": "geodata.gov.md — geoportalul național (AGCC / Î.S. INGEOCAD)",
            }
        )


def link_docs(doc: dict, directory: Path) -> None:
    """Point the collection at its own README and agent guide.

    `portolan readme` writes the file but does not link it, and rashid requires
    the link rather than the file's presence: a README nothing references is a
    README no client will find.
    """
    links = [link for link in doc.get("links", []) if link.get("rel") not in {"describedby", "agents"}]
    if (directory / "README.md").exists():
        links.append({
            "rel": "describedby", "href": "./README.md",
            "type": "text/markdown", "title": "Collection README",
        })
    if (directory / "AGENTS.md").exists():
        links.append({
            "rel": "agents", "href": "./AGENTS.md",
            "type": "text/markdown", "title": "Collection agent guide",
        })
    doc["links"] = links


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
    normalize_assets(doc, src)
    link_docs(doc, dst)
    ensure_provenance(doc, dst.name)
    (dst / "collection.json").write_text(
        json.dumps(doc, indent=2, ensure_ascii=False) + "\n"
    )
    print(f"PROMOTED {src.name}")


def rewrite_child_links(_promoted: list[str], dry_run: bool) -> None:
    """Rebuild the root catalog's child links from every collection on disk.

    Built from `catalog/` rather than from what was just promoted. The WMS
    reference collections are generated straight into `catalog/` and never pass
    through staging, so keying this on the promoted list would silently drop
    them on the next run.
    """
    path = CATALOG / "catalog.json"
    doc = json.loads(path.read_text())
    kept = [link for link in doc["links"] if link.get("rel") != "child"]

    collection_ids = sorted(p.parent.name for p in CATALOG.glob("*/collection.json"))
    for collection_id in collection_ids:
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
        if ".portolan" not in p.parts and not _excluded(p)
    )

    # Two staging directories can hold a collection of the same name, and
    # whichever is promoted last silently wins. That happened once: an
    # abandoned partial extraction shared three collection names with the good
    # run, so the catalog's contents depended on directory iteration order.
    seen: dict[str, Path] = {}
    for src in sources:
        if src.name in seen:
            print(f"CONFLICT {src.name}: {seen[src.name]} and {src}")
            print("  refusing to guess which is current; remove one and rerun")
            return 1
        seen[src.name] = src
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
