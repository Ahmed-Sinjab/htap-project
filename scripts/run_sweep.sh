#!/usr/bin/env bash
# Segment-length sweep: static and adaptive at each length, one sitting.
# Output: results/sweep/L<length>_<mode>/ (queries.csv, events.csv) and a log per run.
set -euo pipefail
cd "$(dirname "$0")/.."

OUT="results/sweep"
mkdir -p "$OUT"

for L in 30 100 300 1000; do
  for mode in static adaptive; do
    echo "== L=$L mode=$mode"
    QUERIES_PER_SEGMENT=$L python3 scripts/adaptive.py "$mode" 3 | tee "$OUT/L${L}_${mode}.log"
    mv "results/day4_${mode}" "$OUT/L${L}_${mode}"
  done
done

echo "Sweep complete: $OUT"
