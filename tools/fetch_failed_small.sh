#!/usr/bin/env bash
# Fetch the layers the extractor cannot page, using the tiled HTTP fetcher.
#
# 21 layers of the maps workspace crash the extractor with SIGSEGV. They share
# exactly one property: every one needs more than a single page from the
# server, which caps responses at 5,000 features. Not one single-page layer
# failed, and the failures recur when the layer is extracted entirely alone,
# so this is the multi-page path rather than the concurrency reported earlier.
#
# tools/fetch_tiled_wfs.py pages the same layers over plain HTTP into DuckDB
# and has fetched eleven large layers without a crash, so the 21 go through it.
# Completeness is proved by tools/verify_tiled.py against the server, as with
# every other tiled layer.

set -uo pipefail
LOG=./staging/failed_small.log
: > "$LOG"

mapfile -t layers < <(grep -E '^!!!' ./staging/extract_maps.log | awk '{print $2}' | sort -u)
echo "routing ${#layers[@]} layer(s) through the tiled fetcher" | tee -a "$LOG"

for layer in "${layers[@]}"; do
  leaf="${layer#*:}"
  slug=$(printf '%s' "$leaf" | tr '[:upper:] ' '[:lower:]_')
  if find "./staging/tiles/$slug" -name '*.parquet' 2>/dev/null | grep -q .; then
    echo "  $layer already present" | tee -a "$LOG"; continue
  fi
  echo "=== $layer" | tee -a "$LOG"
  .venv/bin/python tools/fetch_tiled_wfs.py --layer "$layer" --workers 4 >>"$LOG" 2>&1
  echo "--- $layer exit=$? tiles=$(find "./staging/tiles/$slug" -name '*.parquet' 2>/dev/null | wc -l)" | tee -a "$LOG"
done
echo "=== done" | tee -a "$LOG"
