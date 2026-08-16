#!/usr/bin/env bash
# Collapse each tiled layer into one deduplicated GeoParquet.
#
# The large layers arrive as bounding-box tiles that overlap, so a layer of
# 3.3M features lands as 6.9M rows across 139 files. merge_tiles.py
# deduplicates on the WFS feature id and relabels the geometry EPSG:4026,
# which the GeoJSON round-trip stamps as EPSG:4326.
#
# Output goes into staging/maps_parts/<layer>/, beside the layers the CLI
# extracted normally, so the base map merge reads one uniform tree and does not
# care which path a layer took to get there.
#
# Each merge asks the server for two counts: the layer total, and the count a
# bounding box can reach. They differ when features carry no geometry, which no
# spatial query returns: fence reports 2,020,593 and 2,019,954 respectively.
# Completeness is asserted against the reachable count, so a real fetch gap
# still refuses while an unreachable feature does not block the build.

set -uo pipefail

TILES=./staging/tiles
DEST=./staging/maps_parts
LOG=./staging/consolidate.log

: > "$LOG"
mkdir -p "$DEST"

for dir in "$TILES"/*/; do
  layer=$(basename "$dir")
  [ "$layer" = "terenuri" ] && continue          # cadastral, already merged
  case "$layer" in *_truncated) continue ;; esac # quarantined bad fetch

  target="$DEST/maps_${layer}"
  if [ -f "$target/maps_${layer}.parquet" ]; then
    echo "=== $layer already consolidated" | tee -a "$LOG"
    continue
  fi

  echo "=== $layer" | tee -a "$LOG"
  .venv/bin/python tools/merge_tiles.py \
    --tiles "$dir" \
    --out "$target" \
    --name "maps_${layer}" \
    --key id \
    --layer "maps:${layer}" >>"$LOG" 2>&1
  echo "--- $layer exit=$?" | tee -a "$LOG"
done

echo "=== consolidated: $(find "$DEST" -name 'maps_lm17*.parquet' -o -name 'maps_layer_*.parquet' | wc -l) layer file(s)" | tee -a "$LOG"
