#!/usr/bin/env python3
"""Run every documented SQL block against the published data.

The README and AGENTS.md files under catalog/ promise that their queries
work. This runs each ```sql block that reads a published URL, in a fresh
DuckDB process with a time limit, and fails if any errors. It needs network
access and the `duckdb` Python package, so it is not part of run_all.py. CI
runs it weekly (.github/workflows/doc-queries.yml).

    python3 tests/test_doc_queries.py            # all blocks
    python3 tests/test_doc_queries.py maps/      # blocks under one path
    DOC_QUERY_TIMEOUT=600 DOC_QUERY_JOBS=4 python3 tests/test_doc_queries.py

A block that times out is reported separately from one that fails. Both fail
the run, because a documented query a reader cannot finish is still broken.
A block whose text says `-- long-running:` documents its own cost; it is
listed as skipped, never silently dropped.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog"
BASE = "https://data.source.coop/nlebovits/moldova-geodata/"
S3 = "s3://us-west-2.opendata.source.coop/nlebovits/moldova-geodata/"
TIMEOUT = int(os.environ.get("DOC_QUERY_TIMEOUT", "300"))
JOBS = int(os.environ.get("DOC_QUERY_JOBS", "4"))
FENCE = re.compile(r"^```sql\n(.*?)^```", re.M | re.S)

RUNNER = r"""
import sys, duckdb
# No extensions are preloaded: a reader runs each block in a fresh session,
# so a block that forgets LOAD spatial must fail here too.
con = duckdb.connect()
con.execute(sys.stdin.read()).fetchall()
"""


def blocks(prefix: str) -> list[tuple[str, int, str]]:
    out = []
    for path in sorted(CATALOG.rglob("*.md")):
        rel = path.relative_to(CATALOG).as_posix()
        if not rel.startswith(prefix):
            continue
        text = path.read_text()
        for m in FENCE.finditer(text):
            sql = m.group(1)
            if BASE not in sql and S3 not in sql:
                continue
            line = text.count("\n", 0, m.start()) + 1
            out.append((rel, line, sql))
    return out


def run(block: tuple[str, int, str]) -> tuple[str, int, str, str]:
    rel, line, sql = block
    if "-- long-running:" in sql:
        return rel, line, "skipped", sql.split("-- long-running:", 1)[1].splitlines()[0].strip()
    try:
        r = subprocess.run([sys.executable, "-c", RUNNER], input=sql, text=True,
                           capture_output=True, timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        return rel, line, "timeout", f"over {TIMEOUT} s"
    if r.returncode:
        return rel, line, "error", r.stderr.strip().splitlines()[-1][:300]
    return rel, line, "ok", ""


def main() -> None:
    prefix = sys.argv[1] if len(sys.argv) > 1 else ""
    todo = blocks(prefix)
    with ThreadPoolExecutor(JOBS) as pool:
        results = list(pool.map(run, todo))
    bad = [r for r in results if r[2] not in ("ok", "skipped")]
    skipped = [r for r in results if r[2] == "skipped"]
    for rel, line, status, msg in skipped + bad:
        print(f"{status:7} {rel}:{line}: {msg}")
    ran = len(results) - len(bad) - len(skipped)
    print(f"{ran} of {len(results)} documented queries ran, {len(skipped)} skipped as long-running")
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main()
