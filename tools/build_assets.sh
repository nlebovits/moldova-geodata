#!/usr/bin/env bash
# Register files and build PMTiles and thumbnails for every staged workspace.
#
# Run after extraction and before tools/promote.py. `portolan add` writes
# file:size and file:checksum, generates the PMTiles a collection needs to
# render, and derives a thumbnail from them.
#
# Output goes to a log rather than the terminal. tippecanoe prints a progress
# line per tile, which for a national base map is hundreds of thousands of
# lines of no interest to anyone.
#
# Sequential for the same reason extraction is: the extractor crashes under
# concurrency (portolan-cli#765), and tiling is CPU-bound anyway.

set -uo pipefail

CLI=/home/nissim/Documents/dev/portolan/portolan-cli
LOG=./staging/build_assets.log

: > "$LOG"

workspaces=$(find ./staging -maxdepth 1 -mindepth 1 -type d \
  -not -name 'maps_parts' -not -name 'cadastru_big' -not -name '*_abandoned_*' \
  | sort)

total=$(echo "$workspaces" | wc -l)
i=0
failed=0

for ws in $workspaces; do
  find "$ws" -name 'collection.json' -not -path '*/.portolan/*' | grep -q . || continue
  i=$((i + 1))
  echo "=== [$i/$total] $ws $(date -u +%H:%M:%S)" | tee -a "$LOG"

  ( cd "$ws" && yes | uv run --project "$CLI" portolan add . --pmtiles ) \
    >>"$LOG" 2>&1
  rc=$?

  if [ "$rc" -ne 0 ] && [ "$rc" -ne 141 ]; then
    echo "!!! $ws exit=$rc" | tee -a "$LOG"
    failed=$((failed + 1))
  fi
done

echo "=== assets done: $failed failure(s)" | tee -a "$LOG"
echo "    pmtiles: $(find ./staging -name '*.pmtiles' | wc -l)" | tee -a "$LOG"
echo "    thumbnails: $(find ./staging -name '*.thumb.jpg' | wc -l)" | tee -a "$LOG"
