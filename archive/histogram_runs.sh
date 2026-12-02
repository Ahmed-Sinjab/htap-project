#!/usr/bin/env bash
# Repeats the scan protocol N times, pools all timed values, and draws a
# histogram per segment, so the distribution of run times is visible.
#
# Usage: ./scripts/histogram_runs.sh [N]     (default N=5 protocol repeats)
# Each protocol repeat = run_scans.sh (regenerate, settle, 3 warm-up, 6 kept).
# Output: results/histogram_<timestamp>/ with pooled CSV, summary, and PNG.

set -euo pipefail
cd "$(dirname "$0")/.."

N="${1:-5}"
STAMP="$(date +%Y%m%d_%H%M%S)"
DIR="results/histogram_${STAMP}"
mkdir -p "$DIR"
TMP="$DIR/pooled.tmp"
: > "$TMP"

echo "Running $N protocol repeats into $DIR"

for i in $(seq 1 "$N"); do
  echo "--- repeat $i of $N ---"
  ./scripts/run_scans.sh > /dev/null
  latest="$(ls -t results/scan_timings_*.csv | head -n 1)"
  # tag each row with the repeat number, skip the header
  tail -n +2 "$latest" | awk -v r="$i" '{print r","$0}' >> "$TMP"
done

# add a header to the pooled file
{ echo "repeat,pass,segment,ms"; cat "$TMP"; } > "$DIR/pooled.csv"
rm -f "$TMP"

# summary statistics per segment, and the histogram image
python3 scripts/plot_histogram.py "$DIR/pooled.csv" "$DIR"

echo "Done. Results in $DIR"
