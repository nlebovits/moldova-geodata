#!/usr/bin/env bash
# Everything between "all layers fetched" and "ready to publish".
#
# Ordered deliberately. Each step depends on the one before, and two of them
# refuse rather than continue when a count does not reconcile, because on this
# server a partial result looks exactly like a complete one.
#
#   1. verify   every tiled layer against the server's bbox-reachable count
#   2. consolidate  overlapping tiles into one deduplicated file per layer
#   3. optimize spatial layout: Hilbert order, bbox column, covering metadata
#   4. merge    the 89 base-map layers into one collection, three geometries
#   5. assets   PMTiles and thumbnails via portolan add
#   6. enrich   trilingual metadata and measured descriptions
#   7. guides   agent guides from the data, flagships left alone
#   8. promote  metadata into catalog/, data left in staging
#   9. validate rashid, then the repository's own gates
#
# Nothing here talks to the WFS except step 1, so it can run while the machine
# is otherwise idle without risking the extractor crash.

set -uo pipefail
LOG=./staging/finish.log
: > "$LOG"

step() {
  echo "" | tee -a "$LOG"
  echo "=== $1 $(date -u +%H:%M:%S)" | tee -a "$LOG"
}

step "1/9 verify tiled layers"
.venv/bin/python tools/verify_tiled.py 2>&1 | tee -a "$LOG" | tail -3
if .venv/bin/python tools/verify_tiled.py >/dev/null 2>&1; then
  echo "  all tiled layers reconcile" | tee -a "$LOG"
else
  echo "!!! some layers are short; fix before continuing" | tee -a "$LOG"
  exit 1
fi

step "2/9 consolidate tiles"
./tools/consolidate_tiled.sh >>"$LOG" 2>&1
echo "  consolidated: $(find ./staging/maps_parts -maxdepth 2 -name '*.parquet' | wc -l) layer files" | tee -a "$LOG"

step "3/9 spatial layout"
./tools/spatial_optimize.sh >>"$LOG" 2>&1
echo "  $(grep -c 'Hilbert-sorted' "$LOG" || true) file(s) optimised this run" | tee -a "$LOG"

step "4/9 merge base map"
.venv/bin/python tools/merge_basemap.py --parts staging/maps_parts 2>&1 | tee -a "$LOG" | tail -6

step "5/9 build assets"
./tools/build_assets.sh >>"$LOG" 2>&1
echo "  pmtiles: $(find ./staging -name '*.pmtiles' | wc -l), thumbnails: $(find ./staging -name '*.thumb.jpg' | wc -l)" | tee -a "$LOG"

step "6/9 enrich metadata"
.venv/bin/python tools/enrich.py 2>&1 | tail -2 | tee -a "$LOG"

step "7/9 agent guides"
.venv/bin/python tools/write_agents.py --root staging 2>&1 | tail -2 | tee -a "$LOG"

step "8/9 promote"
.venv/bin/python tools/promote.py 2>&1 | tail -3 | tee -a "$LOG"

step "9/9 validate"
.venv/bin/rashid check catalog/ --no-data 2>&1 | grep -E '^(error|warning|info|OK)' | tee -a "$LOG"
PATH="$PWD/.venv/bin:$PATH" .venv/bin/python tests/run_all.py 2>&1 | tail -8 | tee -a "$LOG"

echo "" | tee -a "$LOG"
echo "=== build finished $(date -u +%H:%M:%S)" | tee -a "$LOG"
