#!/usr/bin/env bash
# Retry, one at a time, whatever the concurrent pass could not extract.
#
# Concurrency is worth having and it is not free. At five simultaneous
# extractions, six of twenty-five layers died with SIGSEGV (exit 139) — a rate
# of roughly a quarter, on layers that extract cleanly when run alone. The
# crash is in the extractor, not in the data.
#
# The trade is still good, because each layer runs in its own process: a crash
# costs one layer rather than the batch, and the survivors arrive several times
# faster than a sequential run would deliver them. This pass then picks up the
# casualties sequentially, where they succeed.
#
# Run after tools/extract_maps.sh. Reads its log for failures.

set -uo pipefail

CLI=/home/nissim/Documents/dev/portolan/portolan-cli
URL=https://geodata.gov.md/geoserver/maps/wfs
PARTS=./staging/maps_parts
LOG=./staging/extract_maps.log
RETRY_LOG=./staging/retry.log

: > "$RETRY_LOG"

mapfile -t failed < <(grep -E '^!!!' "$LOG" | awk '{print $2}' | sort -u)

if [ "${#failed[@]}" -eq 0 ]; then
  echo "nothing to retry"
  exit 0
fi

echo "retrying ${#failed[@]} layer(s), one at a time" | tee -a "$RETRY_LOG"

still_failing=0
for layer in "${failed[@]}"; do
  leaf="${layer#*:}"
  slug=$(printf '%s' "$leaf" | tr '[:upper:] ' '[:lower:]_')

  if find "$PARTS/$slug" -name '*.parquet' 2>/dev/null | grep -q .; then
    echo "  $layer already present" | tee -a "$RETRY_LOG"
    continue
  fi

  echo "  retrying $layer" | tee -a "$RETRY_LOG"
  yes | uv run --project "$CLI" portolan extract wfs \
    "$URL" "$PARTS/$slug" \
    --wfs-version 2.0.0 --workers 1 --timeout 1800 --retries 5 \
    --no-auto-tile --layers "*:${leaf}" >>"$RETRY_LOG" 2>&1
  rc=$?

  if find "$PARTS/$slug" -name '*.parquet' 2>/dev/null | grep -q .; then
    echo "    recovered" | tee -a "$RETRY_LOG"
  else
    echo "    STILL FAILING exit=$rc" | tee -a "$RETRY_LOG"
    still_failing=$((still_failing + 1))
  fi
done

echo "=== retry done: $still_failing layer(s) still failing" | tee -a "$RETRY_LOG"
