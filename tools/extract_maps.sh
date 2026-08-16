#!/usr/bin/env bash
# The maps workspace, 132 layers, one process and one output directory each.
#
# Three constraints forced this shape, in the order they were discovered.
#
# 1. A single run over the whole workspace segfaults (SIGSEGV, exit 139)
#    part-way through: after 3 layers with auto-tiling, after 7 without. A
#    crash takes every remaining layer with it, so each layer gets its own
#    process.
#
# 2. `--workers 1` and `--no-auto-tile`. maps:lm17_line_brick_wall segfaults
#    under auto-tiling and extracts cleanly without it, and the crash that
#    survived --no-auto-tile happened while two layers were paging at once.
#
# 3. Each layer needs its own output directory. Pointed at a directory that is
#    already a catalog, the extractor writes the data and the styles and then
#    aborts with "[PRTLN-CAT001] Catalog already exists" before writing
#    collection.json. That left 16 Parquet files and one collection.json. The
#    parts are merged into staging/maps afterwards, which keeps the per-layer
#    STAC the extractor seeds from the WFS capabilities.
#
# Completeness is proved by tools/verify_counts.py against the server's own
# resultType=hits, never inferred from an exit code.

set -uo pipefail

CLI=/home/nissim/Documents/dev/portolan/portolan-cli
URL=https://geodata.gov.md/geoserver/maps/wfs
PARTS=./staging/maps_parts
DEST=./staging/maps
LOG=./staging/extract_maps.log
LAYERS=./staging/maps_layers.txt

: > "$LOG"
mkdir -p "$PARTS" "$DEST"

if [ ! -s "$LAYERS" ]; then
  echo "missing layer list: $LAYERS" >&2
  exit 1
fi

total=$(wc -l < "$LAYERS")
i=0
failed=0

while read -r layer; do
  [ -z "$layer" ] && continue
  i=$((i + 1))
  leaf="${layer#*:}"
  slug=$(printf '%s' "$leaf" | tr '[:upper:] ' '[:lower:]_')
  part="$PARTS/$slug"

  # Already merged by an earlier run.
  if find "$DEST" -maxdepth 2 -name 'collection.json' -path "*${slug}*" \
     | grep -q .; then
    echo "[$i/$total] $layer (already done)" >>"$LOG"
    continue
  fi

  echo "[$i/$total] $layer" | tee -a "$LOG"
  yes | uv run --project "$CLI" portolan extract wfs \
    "$URL" "$part" \
    --wfs-version 2.0.0 --workers 1 --timeout 900 --retries 5 \
    --no-auto-tile --layers "*:${leaf}" >>"$LOG" 2>&1
  rc=$?

  if [ "$rc" -ne 0 ] && [ "$rc" -ne 141 ]; then
    echo "!!! $layer exit=$rc" | tee -a "$LOG"
    failed=$((failed + 1))
    continue
  fi

  # Move the collection directory into the shared workspace. Only directories
  # holding a collection.json move; the part's own catalog.json is discarded,
  # since staging/maps already has one.
  for dir in "$part"/*/; do
    [ -f "${dir}collection.json" ] || continue
    name=$(basename "$dir")
    if [ -e "$DEST/$name" ]; then
      echo "    skip merge, $name already present" >>"$LOG"
      continue
    fi
    mv "$dir" "$DEST/$name"
  done
done < "$LAYERS"

echo "=== maps: $(find "$DEST" -name 'collection.json' | wc -l) collections, $(find "$DEST" -name '*.parquet' | wc -l) parquet, $failed failure(s)" \
  | tee -a "$LOG"
