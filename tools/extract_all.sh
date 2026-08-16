#!/usr/bin/env bash
# Extract every WFS-enabled workspace on geodata.gov.md into ./staging.
#
# The three large cadastral layers (terenuri 5.2M, cladiri 1.8M,
# adresa_point 856k) are excluded here and extracted in a second pass, so a
# pipeline fault shows up on a small layer rather than after hours of paging.
#
# WFS 2.0.0 is pinned deliberately. The server auto-negotiates otherwise, and
# its backends do not agree on every layer title.

set -uo pipefail

CLI=/home/nissim/Documents/dev/portolan/portolan-cli
BASE=https://geodata.gov.md/geoserver
OUT=./staging
LOG=./staging/extract.log

mkdir -p "$OUT"
: > "$LOG"

run() {
  local ws="$1"; shift
  echo "=== $ws $(date -u +%H:%M:%S) ===" | tee -a "$LOG"
  yes | uv run --project "$CLI" portolan extract wfs \
    "$BASE/$ws/wfs" "$OUT/$ws" \
    --wfs-version 2.0.0 --workers 2 --timeout 900 \
    "$@" >>"$LOG" 2>&1
  local rc=$?
  local n
  n=$(find "$OUT/$ws" -name '*.parquet' 2>/dev/null | wc -l)
  echo "--- $ws exit=$rc parquet=$n" | tee -a "$LOG"
}

# Layer patterns match the full `workspace:layer` name, so a bare `terenuri`
# matches nothing and silently extracts everything. Naming the wanted layers
# explicitly fails visibly instead: a typo yields zero layers, not 5.2 million
# features nobody asked for.
CADASTRU_SMALL='*:UAT1,*:UAT2,*:UAT1_intravelan,*:Strazi_RM,*:sector_cadastral,*:delimitarea2003'

run rgn
run risk
run corine
run moldsilva
run utilities
run caroiaj
run cadastru_data --layers "$CADASTRU_SMALL"
run maps

echo "=== ALL DONE $(date -u +%H:%M:%S) ===" | tee -a "$LOG"
find "$OUT" -name '*.parquet' | wc -l | xargs echo "total parquet files:"
