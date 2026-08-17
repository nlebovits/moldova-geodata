#!/usr/bin/env bash
# Put every collection in MOLDREF99 / Moldova TM (EPSG:4026).
#
# The catalog arrived split down the middle without anyone deciding it should
# be: 85 collections in projected metres and 90 in WGS84 degrees. The split
# follows the extraction path, not the data. `portolan extract wfs` reprojects
# to WGS84 unless told otherwise, while the tiled fetcher written for this
# build asks for no output CRS and gets the server's native MOLDREF99.
#
# Nothing was mislabelled — every file's declared CRS matches its coordinates —
# so this is a consistency problem rather than a correctness one. It surfaced
# because DuckDB refused to union the two halves when merging the base map,
# which is the correct behaviour and the only reason it was caught.
#
# MOLDREF99 wins because it is what the source publishes. A consumer who needs
# native coordinates cannot recover them from a reprojected file, and a
# Moldovan surveyor needs metres. WGS84 is one ST_Transform away for anyone who
# wants it, and the PMTiles are Web Mercator regardless.
#
# The round trip costs about a nanometre: a point at 232107.762 m comes back as
# 232107.76200000104 m.

set -uo pipefail

CLI=/home/nissim/Documents/dev/portolan/portolan-cli
LOG=./staging/unify_crs.log
: > "$LOG"

converted=0
skipped=0
failed=0

for file in $(find ./staging -name '*.parquet' \
                -not -path '*/tiles/*' -not -path '*_truncated/*' \
                -not -path '*/maps_merged/*' | sort); do
  name=$(basename "$file")

  # Degrees or metres? The data answers this; the label is only checked after.
  kind=$(.venv/bin/python - "$file" <<'PY'
import sys, duckdb
con = duckdb.connect()
con.execute("INSTALL spatial; LOAD spatial;")
try:
    x = con.execute("SELECT max(ST_XMax(geometry)) FROM read_parquet(?)", [sys.argv[1]]).fetchone()[0]
except Exception:
    print("skip"); raise SystemExit
print("degrees" if x is not None and abs(x) <= 180 else "metres")
PY
)

  if [ "$kind" != "degrees" ]; then
    skipped=$((skipped + 1))
    continue
  fi

  out="${file%.parquet}.crs.parquet"
  if uv run --project "$CLI" gpio convert reproject "$file" "$out" \
       --dst-crs EPSG:4026 >>"$LOG" 2>&1 && [ -s "$out" ]; then
    mv "$out" "$file"
    converted=$((converted + 1))
    echo "  $name -> EPSG:4026" | tee -a "$LOG"
  else
    failed=$((failed + 1))
    rm -f "$out"
    echo "!!! $name failed to reproject" | tee -a "$LOG"
  fi
done

echo "=== reprojected=$converted already-metric=$skipped failed=$failed" | tee -a "$LOG"
