#!/usr/bin/env bash
# Extract one large layer a raion at a time, using the extractor's own --bbox.
#
# geoparquet-io already tiles: --auto-tile subdivides the bbox and retries, and
# its own source calls this "auto-tile mode to bypass server startIndex limits".
# It does not help here, because it triggers on the server *rejecting* a deep
# startIndex. geodata.gov.md accepts them and simply gets slower, until a
# request exceeds the gateway timeout and comes back 504. The probe never
# trips, so tiling never engages.
#
# The 504s are intermittent rather than structural. Measured directly, offsets
# of 0, 50,000, and 200,000 all return 200 in 6-11 seconds, yet the extractor
# saw 504 at offset 50,000 minutes earlier. Large requests occasionally exceed
# the gateway timeout under the server's own load.
#
# Smaller requests are therefore the whole fix. Each raion holds roughly 150k
# parcels, which pages in two or three requests instead of 53, and a failure
# costs one raion rather than the layer. This uses --bbox, a documented flag,
# and leaves paging, sorting, CRS handling, and deduplication to the extractor.
#
# Re-running skips raions already extracted.

set -uo pipefail

CLI=/home/nissim/Documents/dev/portolan/portolan-cli
LAYER=${LAYER:-terenuri}
WORKSPACE=${WORKSPACE:-cadastru_data}
URL="https://geodata.gov.md/geoserver/${WORKSPACE}/wfs"
OUT="./staging/by_raion/${LAYER}"
LOG="./staging/by_raion_${LAYER}.log"
BBOXES=./staging/uat2_bboxes.json

mkdir -p "$OUT"
: > "$LOG"

total=$(python3 -c "import json;print(len(json.load(open('$BBOXES'))))")
i=0; failed=0; skipped=0

while IFS=$'\t' read -r name bbox; do
  i=$((i + 1))
  slug=$(printf '%s' "$name" | tr '[:upper:] ' '[:lower:]_' | tr -cd 'a-z0-9_-')

  if find "$OUT/$slug" -name '*.parquet' 2>/dev/null | grep -q .; then
    skipped=$((skipped + 1)); continue
  fi

  echo "[$i/$total] $name" | tee -a "$LOG"
  yes | uv run --project "$CLI" portolan extract wfs \
    "$URL" "$OUT/$slug" \
    --wfs-version 2.0.0 --workers 1 --timeout 1800 --retries 5 \
    --layers "*:${LAYER}" --bbox "$bbox" >>"$LOG" 2>&1

  if find "$OUT/$slug" -name '*.parquet' 2>/dev/null | grep -q .; then
    echo "    ok" | tee -a "$LOG"
  else
    echo "!!! $name failed" | tee -a "$LOG"
    failed=$((failed + 1))
  fi
done < <(python3 -c "
import json
for u in json.load(open('$BBOXES')):
    print(u['name'] + '\t' + ','.join(f'{v:.3f}' for v in u['bbox']))
")

echo "=== $LAYER: $(find "$OUT" -name '*.parquet' | wc -l) raion file(s), $skipped skipped, $failed failed" | tee -a "$LOG"
