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
#   9. trilingual  WMS item titles, README and AGENTS.md intros, in catalog/
#  10. thumbnails  re-render from styles, then repair the WMS reference cards
#  11. digests  recompute file:size and file:checksum for edited files
#  12. validate rashid, then the repository's own gates
#
# Steps 9 to 11 run against catalog/ rather than staging/, because they edit
# documents promote.py has already copied. Step 11 has to come last of the
# three: rewriting a README invalidates the checksum the catalog declares for
# it, and promote.py fills digests in only when absent, never refreshing one.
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

step "1/12 verify tiled layers"
.venv/bin/python tools/verify_tiled.py 2>&1 | tee -a "$LOG" | tail -3
if .venv/bin/python tools/verify_tiled.py >/dev/null 2>&1; then
  echo "  all tiled layers reconcile" | tee -a "$LOG"
else
  echo "!!! some layers are short; fix before continuing" | tee -a "$LOG"
  exit 1
fi

step "2/12 consolidate tiles"
./tools/consolidate_tiled.sh >>"$LOG" 2>&1
echo "  consolidated: $(find ./staging/maps_parts -maxdepth 2 -name '*.parquet' | wc -l) layer files" | tee -a "$LOG"

step "3/12 spatial layout"
./tools/spatial_optimize.sh >>"$LOG" 2>&1
echo "  $(grep -c 'Hilbert-sorted' "$LOG" || true) file(s) optimised this run" | tee -a "$LOG"

step "4/12 merge base map"
.venv/bin/python tools/merge_basemap.py --parts staging/maps_parts 2>&1 | tee -a "$LOG" | tail -6

step "5/12 build assets"
./tools/build_assets.sh >>"$LOG" 2>&1
echo "  pmtiles: $(find ./staging -name '*.pmtiles' | wc -l), thumbnails: $(find ./staging -name '*.thumb.jpg' | wc -l)" | tee -a "$LOG"

step "6/12 enrich metadata"
.venv/bin/python tools/enrich.py 2>&1 | tail -2 | tee -a "$LOG"

step "7/12 agent guides"
.venv/bin/python tools/write_agents.py --root staging 2>&1 | tail -2 | tee -a "$LOG"

step "8/12 promote"
.venv/bin/python tools/promote.py 2>&1 | tail -3 | tee -a "$LOG"

step "9/12 trilingual metadata and docs"
.venv/bin/python tools/translate_wms_items.py 2>&1 | tail -3 | tee -a "$LOG"
.venv/bin/python tools/write_readme_intro.py 2>&1 | tail -2 | tee -a "$LOG"
.venv/bin/python tools/write_agents_intro.py 2>&1 | tail -2 | tee -a "$LOG"

step "10/12 thumbnails"
.venv/bin/python tools/render_thumbnails.py 2>&1 | tail -4 | tee -a "$LOG"
.venv/bin/python tools/wms_collection_thumbs.py 2>&1 | tail -3 | tee -a "$LOG"

step "11/12 asset digests"
.venv/bin/python tools/refresh_asset_digests.py 2>&1 | tail -2 | tee -a "$LOG"

step "12/12 validate"
.venv/bin/rashid check catalog/ --no-data 2>&1 | grep -E '^(error|warning|info|OK)' | tee -a "$LOG"
PATH="$PWD/.venv/bin:$PATH" .venv/bin/python tests/run_all.py 2>&1 | tail -8 | tee -a "$LOG"

echo "" | tee -a "$LOG"
echo "=== build finished $(date -u +%H:%M:%S)" | tee -a "$LOG"
