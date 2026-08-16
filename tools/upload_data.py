#!/usr/bin/env python3
"""Upload data assets from `staging/` into the same bucket prefix as the catalog.

`tools/publish.py` syncs `catalog/` and nothing else, which is the boundary
that keeps a scratch file out of a public bucket. Data files are too large for
git, so they never reach `catalog/` and need this second road to the bucket.

Everything that decides *where* a file lands and *whether* it changed is
imported from publish.py rather than reimplemented, so the two uploaders cannot
drift apart on change detection, content types, or the sentinel guard.

Scope is narrowed twice. Only files under a promoted collection directory are
considered, and only an allow-list of suffixes is uploaded. An allow-list stays
correct when new scratch appears in staging; an exclusion list does not.

Usage:
    python3 tools/upload_data.py             # dry run
    python3 tools/upload_data.py --confirm   # upload
    python3 tools/upload_data.py --force     # re-upload unchanged objects
"""

from __future__ import annotations

import argparse
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from publish import (  # noqa: E402
    Upload,
    content_type_for,
    is_unchanged,
    load_config,
    remote_index,
    split_s3_uri,
    unedited_sentinels,
)

REPO = Path(__file__).resolve().parent.parent
STAGING = REPO / "staging"
CATALOG = REPO / "catalog"

# Data formats this catalog ships. Anything not listed stays in staging, which
# is where the extractor's intermediates and reports live.
DATA_SUFFIXES = {
    ".parquet",
    ".pmtiles",
    ".tif",
    ".tiff",
    ".png",
    ".jpg",
    ".webp",
}

# Metadata that publish.py already carries from catalog/. Uploading it here as
# well would race the other publisher for the same key.
SKIP_NAMES = {"collection.json", "catalog.json", "versions.json"}
SKIP_DIRS = {"styles", "legends", "sources", ".portolan"}


def promoted_ids() -> set[str]:
    """Collections that exist in catalog/, so their data belongs in the bucket.

    Uploading data for a collection that was never promoted would leave orphan
    objects no STAC document points at.
    """
    return {p.parent.name for p in CATALOG.glob("*/collection.json")}


def collect(config: dict[str, str]) -> tuple[list[Upload], list[Path]]:
    """Data uploads, and the files skipped for not matching the allow-list."""
    _, prefix = split_s3_uri(config["write_prefix"])
    allowed = promoted_ids()
    uploads: list[Upload] = []
    skipped: list[Path] = []

    for path in sorted(STAGING.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(STAGING)
        if len(rel.parts) < 2:
            continue

        collection = rel.parts[1]
        if collection not in allowed:
            continue
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if path.name in SKIP_NAMES or path.name.startswith("."):
            continue

        if path.suffix.lower() not in DATA_SUFFIXES:
            skipped.append(path)
            continue

        # Data sits beside its collection.json in the bucket, so the relative
        # hrefs the extractor wrote resolve without rewriting.
        inner = Path(*rel.parts[2:]) if len(rel.parts) > 2 else Path(path.name)
        key_path = f"{collection}/{inner.as_posix()}"
        key = f"{prefix}/{key_path}" if prefix else key_path
        uploads.append(Upload(path, key, content_type_for(path)))

    return uploads, skipped


def report(uploads: list[Upload], skipped: list[Path]) -> None:
    by_suffix: dict[str, list[int]] = collections.defaultdict(list)
    for upload in uploads:
        by_suffix[upload.local.suffix.lower()].append(upload.local.stat().st_size)

    print("\nwould upload, by suffix:")
    for suffix, sizes in sorted(by_suffix.items()):
        total = sum(sizes) / 1e6
        print(f"  {suffix:<10} {len(sizes):>5} files  {total:>10.1f} MB")

    grand = sum(sum(s) for s in by_suffix.values()) / 1e6
    print(f"  {'TOTAL':<10} {len(uploads):>5} files  {grand:>10.1f} MB")

    if skipped:
        by_skip = collections.Counter(p.suffix.lower() or "(none)" for p in skipped)
        print("\nheld back, not in the allow-list:")
        for suffix, count in sorted(by_skip.items()):
            print(f"  {suffix:<10} {count:>5} files")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--confirm", action="store_true", help="actually upload")
    parser.add_argument("--force", action="store_true", help="re-upload unchanged")
    args = parser.parse_args()

    config = load_config()
    stale = unedited_sentinels(config)
    if stale:
        sys.exit(f"refusing to upload: unedited sentinel(s) {', '.join(stale)}")

    bucket, prefix = split_s3_uri(config["write_prefix"])
    uploads, skipped = collect(config)
    if not uploads:
        print("no data files to upload")
        return 0

    report(uploads, skipped)

    if not args.confirm:
        print(f"\ndry run. destination s3://{bucket}/{prefix}")
        print("re-run with --confirm to upload")
        return 0

    index = {} if args.force else remote_index(bucket, prefix)
    import boto3

    client = boto3.client("s3")

    sent = unchanged = 0
    for upload in uploads:
        if not args.force and is_unchanged(upload, index):
            unchanged += 1
            continue
        client.upload_file(
            str(upload.local),
            bucket,
            upload.key,
            ExtraArgs={"ContentType": upload.content_type},
        )
        sent += 1
        print(f"  sent {upload.key}")

    print(f"\nuploaded={sent} unchanged={unchanged}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
