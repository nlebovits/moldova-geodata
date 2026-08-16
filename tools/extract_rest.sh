#!/usr/bin/env bash
# Extract the two workspaces still outstanding: cadastru_data (small layers
# only) and maps. Kept separate from extract_all.sh so a rerun does not repeat
# the seven workspaces that already finished.

set -uo pipefail

CLI=/home/nissim/Documents/dev/portolan/portolan-cli
BASE=https://geodata.gov.md/geoserver
OUT=./staging
LOG=./staging/extract2.log

: > "$LOG"

run() {
  local ws="$1"; shift
  echo "=== $ws $(date -u +%H:%M:%S) ===" | tee -a "$LOG"
  yes | uv run --project "$CLI" portolan extract wfs \
    "$BASE/$ws/wfs" "$OUT/$ws" \
    --wfs-version 2.0.0 --workers 2 --timeout 900 --retries 5 \
    "$@" >>"$LOG" 2>&1
  local rc=$?
  echo "--- $ws exit=$rc parquet=$(find "$OUT/$ws" -name '*.parquet' 2>/dev/null | wc -l)" | tee -a "$LOG"
}

run cadastru_data --layers '*:UAT1,*:UAT2,*:UAT1_intravelan,*:Strazi_RM,*:sector_cadastral,*:delimitarea2003'
run maps

echo "=== DONE $(date -u +%H:%M:%S) ===" | tee -a "$LOG"
