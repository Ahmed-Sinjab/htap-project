#!/usr/bin/env bash
# Sensitivity of the adaptive tool to its decision window (analogue of paper Figure 12).
# One adaptive run per window size, 100 queries per segment, one round.
# The phase length is 100 so that every window up to 40 can trigger inside a phase.
set -euo pipefail
cd "$(dirname "$0")/.."

OUT="results/window_sweep"
mkdir -p "$OUT"

for W in 5 10 20 40; do
  echo "== WINDOW=$W"
  WINDOW=$W QUERIES_PER_SEGMENT=100 python3 scripts/adaptive.py adaptive 1 | tee "$OUT/W${W}.log"
  rm -rf "$OUT/W${W}"
  mv results/day4_adaptive "$OUT/W${W}"
done

python3 scripts/plot_window_sweep.py
echo "Done: $OUT"
