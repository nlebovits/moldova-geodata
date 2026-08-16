#!/usr/bin/env bash
# The two large cadastral layers: 5.2M parcels and 1.8M buildings.
#
# These are the flagship collections. Parcels, buildings, and addresses are
# what people come to a national cadastre for, so they are extracted before
# the base map rather than after it.
#
# Measured on adresa_point, 855,851 features: 4m26s wall clock and 1.06 GB
# peak RSS, single worker, paging without auto-tile. Scaling that rate gives
# roughly 27 minutes for terenuri and 10 for cladiri.
#
# --no-auto-tile because the auto-tile path segfaults (portolan-cli#765).
# Paging alone returns layers complete, which tools/verify_counts.py proves
# against the server's own resultType=hits rather than trusting an exit code.
#
# Each layer extracts to its own directory, because extracting into an
# existing catalog aborts before writing collection.json (portolan-cli#767).

set -uo pipefail

CLI=/home/nissim/Documents/dev/portolan/portolan-cli
URL=https://geodata.gov.md/geoserver/cadastru_data/wfs
PARTS=./staging/cadastru_big
DEST=./staging/cadastru_data
LOG=./staging/extract_big.log

mkdir -p "$PARTS" "$DEST"
: > "$LOG"

for leaf in cladiri terenuri; do
  target="cadastru_data_${leaf}"
  if [ -e "$DEST/$target" ]; then
    echo "=== $leaf already present, skipping" | tee -a "$LOG"
    continue
  fi

  echo "=== $leaf $(date -u +%H:%M:%S)" | tee -a "$LOG"
  yes | uv run --project "$CLI" portolan extract wfs \
    "$URL" "$PARTS/$leaf" \
    --wfs-version 2.0.0 --workers 1 --timeout 3600 --retries 5 \
    --no-auto-tile --layers "*:${leaf}" >>"$LOG" 2>&1
  rc=$?
  echo "--- $leaf exit=$rc $(date -u +%H:%M:%S)" | tee -a "$LOG"

  for dir in "$PARTS/$leaf"/*/; do
    [ -f "${dir}collection.json" ] || continue
    name=$(basename "$dir")
    [ -e "$DEST/$name" ] && continue
    mv "$dir" "$DEST/$name" && echo "    merged $name" | tee -a "$LOG"
  done
done

echo "=== cadastral done: $(find "$DEST" -name 'collection.json' | wc -l) collections" | tee -a "$LOG"
