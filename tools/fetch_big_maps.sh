#!/usr/bin/env bash
# Fetch the twelve maps layers too large to page off this server.
#
# 15.0M of the 17.1M features this catalog keeps from the maps workspace sit in
# these twelve. Each would hit the same wall as the parcel layer: the server
# does not reject deep startIndex values, it slows down until a request exceeds
# the gateway timeout and returns 504.
#
# They earn the effort. Every one carries `z`, populated on every row sampled,
# and WCS is disabled server-wide so the DTM and hillshades cannot be mirrored.
# These layers are the only elevation data this catalog can carry:
# spot_height_peak is a national point set, contour_line the matching contours,
# and roof_area gives building heights at national scale.
#
# Six workers. The concurrency crash in portolan-cli#765 is in the extractor's
# tiling path, and this goes nowhere near it: plain HTTP into DuckDB. Measured
# at 53 tiles in 5 minutes against roughly 1 per minute serial.

set -uo pipefail

LAYERS=(
  lm17_area_roof_area
  lm17_line_roof_outline
  lm17_line_fence
  lm17_point_pole
  lm17_point_spot_height_peak
  lm17_line_contour_line
  layer_2001_line
  lm17_line_track4wd_centre_line
  lm17_point_pole_power_line
  lm17_line_unspecified_limits
  lm17_line_road_centre_line
  lm17_line_road_edge
)

LOG=./staging/big_maps.log
: > "$LOG"

for layer in "${LAYERS[@]}"; do
  echo "=== $layer $(date -u +%H:%M:%S)" | tee -a "$LOG"
  .venv/bin/python tools/fetch_tiled_wfs.py \
    --layer "maps:${layer}" --workers 6 >>"$LOG" 2>&1
  echo "--- $layer exit=$? tiles=$(find ./staging/tiles/${layer} -name '*.parquet' 2>/dev/null | wc -l)" \
    | tee -a "$LOG"
done

echo "=== big maps done $(date -u +%H:%M:%S)" | tee -a "$LOG"
