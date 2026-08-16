#!/usr/bin/env bash
# The curated maps layers, one process and one output directory each.
#
# staging/maps_layers.txt is written by tools/curate_maps.py and holds only the
# layers this catalog keeps: the 90 lm17_* layers that merge into the base map
# and the 34 thematic layers that stand on their own. The 12.4M contour labels
# and the superseded 2011 linework are not in it.
#
# One directory per layer because extracting into an existing catalog aborts
# before writing collection.json (portolan-cli#767). --no-auto-tile because the
# auto-tile path segfaults (portolan-cli#765); paging alone returns layers
# complete, which tools/verify_counts.py proves against the server.
#
# Re-running skips whatever already landed, so a stopped run resumes.
#
# JOBS defaults to 1, and that is a measured choice rather than caution.
#
# The server is not the bottleneck: it delivers about 26,000 features/second
# over plain curl, while a single extraction process manages about 3,200. The
# limit is client-side Hilbert ordering and Parquet writing. That looks like an
# invitation to run several extractions at once on a 16-core machine.
#
# It is not. At five concurrent processes, 10 of 29 layers died with SIGSEGV,
# and measured throughput was 6 layers in 180s against roughly 5.4 sequential:
# an 11% gain, entirely consumed by re-running the 40% that crashed. The
# extractor has some process-external state that does not survive concurrency
# (portolan-cli#765). Raise JOBS only if that is fixed upstream.

set -uo pipefail

CLI=/home/nissim/Documents/dev/portolan/portolan-cli
URL=https://geodata.gov.md/geoserver/maps/wfs
PARTS=./staging/maps_parts
LOG=./staging/extract_maps.log
LAYERS=./staging/maps_layers.txt

mkdir -p "$PARTS"
: > "$LOG"

total=$(wc -l < "$LAYERS")
i=0; skipped=0

JOBS=${JOBS:-1}

while read -r layer; do
  [ -z "$layer" ] && continue
  i=$((i + 1))
  leaf="${layer#*:}"
  slug=$(printf '%s' "$leaf" | tr '[:upper:] ' '[:lower:]_')

  if find "$PARTS/$slug" -name '*.parquet' 2>/dev/null | grep -q . ; then
    skipped=$((skipped + 1)); continue
  fi
  if find ./staging/maps -maxdepth 2 -name '*.parquet' -path "*${slug}*" 2>/dev/null | grep -q . ; then
    skipped=$((skipped + 1)); continue
  fi

  while [ "$(jobs -rp | wc -l)" -ge "$JOBS" ]; do wait -n; done

  echo "[$i/$total] $layer" >>"$LOG"
  (
    yes | uv run --project "$CLI" portolan extract wfs \
      "$URL" "$PARTS/$slug" \
      --wfs-version 2.0.0 --workers 1 --timeout 1800 --retries 5 \
      --no-auto-tile --layers "*:${leaf}" >>"$LOG" 2>&1
    rc=$?
    if [ "$rc" -ne 0 ] && [ "$rc" -ne 141 ]; then
      echo "!!! $layer exit=$rc" >>"$LOG"
    fi
  ) &
done < "$LAYERS"

wait
failed=$(grep -cE "^!!!" "$LOG" || true)

echo "=== maps done: parquet=$(find "$PARTS" -name '*.parquet' | wc -l) skipped=$skipped failed=$failed" >>"$LOG"
