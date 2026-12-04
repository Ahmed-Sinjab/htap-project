#!/usr/bin/env bash
# Phase-length sweep at 14,400 rows (one chunk). Writes results/sweep_tiny, so the
# 144,000-row results in results/sweep are not touched.
set -euo pipefail
cd "$(dirname "$0")/.."
export DATA_SQL=sql/generate_data_tiny.sql
OUT="results/sweep_tiny"
mkdir -p "$OUT"
for L in 30 100 300 1000; do
  for mode in static adaptive; do
    echo "== L=$L mode=$mode"
    QUERIES_PER_SEGMENT=$L python3 scripts/adaptive.py "$mode" 3 | tee "$OUT/L${L}_${mode}.log"
    rm -rf "$OUT/L${L}_${mode}"
    mv "results/day4_${mode}" "$OUT/L${L}_${mode}"
  done
done
echo "Sweep complete: $OUT"
