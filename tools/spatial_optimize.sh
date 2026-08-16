#!/usr/bin/env bash
# Bring every hand-merged collection up to the layout the extractor produces.
#
# `portolan extract wfs` Hilbert-orders its output, adds a bbox struct column,
# and writes the GeoParquet 1.1 covering metadata that ties the two together.
# The collections merged by tools/merge_tiles.py had none of that, because a
# plain DuckDB COPY writes rows in whatever order they arrive.
#
# It is not a small difference. On a collection that has it, a bounding-box
# prefilter ahead of ST_Within runs the same query 7.3x faster, because
# Hilbert ordering makes row groups spatially coherent and the bbox statistics
# then prune most of them unread. Without ordering, every row group overlaps
# every query window and the statistics prune nothing.
#
# The largest collections in this catalog were the ones missing it: 5.2M
# parcels, 3.3M roof polygons, 2.0M fences. Exactly the files where a reader
# most needs the query to be cheap.
#
# gpio does all three steps, and is the same library the extractor uses, so
# the result is byte-for-byte the same shape rather than an approximation.

set -uo pipefail

CLI=/home/nissim/Documents/dev/portolan/portolan-cli
LOG=./staging/spatial_optimize.log
: > "$LOG"

optimize() {
  local file="$1"
  local name
  name=$(basename "$file")
  local work="${file%.parquet}.opt.parquet"

  # Already carries a bbox struct: the extractor wrote this one.
  if .venv/bin/python -c "
import pyarrow.parquet as pq, sys
sys.exit(0 if 'bbox' in pq.ParquetFile('$file').schema_arrow.names else 1)
" 2>/dev/null; then
    echo "  $name: already has bbox, skipping" | tee -a "$LOG"
    return
  fi

  echo "=== $name" | tee -a "$LOG"
  # `gpio add bbox` writes the column and the GeoParquet 1.1 covering
  # metadata together, so the separate bbox-metadata step is not needed.
  # Both intermediates must end in .parquet; gpio rejects any other extension.
  local boxed="${file%.parquet}.bbox.parquet"
  uv run --project "$CLI" gpio sort hilbert "$file" "$work" >>"$LOG" 2>&1 \
    && uv run --project "$CLI" gpio add bbox "$work" "$boxed" >>"$LOG" 2>&1

  if [ -f "$boxed" ]; then
    mv "$boxed" "$file"
    rm -f "$work"
    echo "  $name: Hilbert-sorted, bbox column and covering added" | tee -a "$LOG"
  else
    echo "!!! $name: optimisation failed, left unchanged" | tee -a "$LOG"
    rm -f "$work" "$boxed"
  fi
}

# Only published collection files, never the intermediate tiles.
for file in $(find ./staging -mindepth 3 -maxdepth 3 -name '*.parquet' \
                -not -path '*/tiles/*' -not -path '*/parcels_tiles/*' \
                -not -path '*_truncated/*' | sort); do
  optimize "$file"
done

echo "=== spatial optimisation done" | tee -a "$LOG"
