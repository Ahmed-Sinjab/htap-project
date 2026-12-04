#!/usr/bin/env bash
# Medium-size session (1.44M rows): control, static and adaptive at three phase
# lengths, control again. One sitting, one machine state.
set -euo pipefail
cd "$(dirname "$0")/.."
export DATA_SQL=sql/generate_data_medium.sql

OUT="results/medium_session_$(date +%Y%m%d_%H%M)"
mkdir -p "$OUT"
echo "Session folder: $OUT"

echo "== control (start): id, 3 repeats"
./scripts/run_config.sh id 3
mv results/day3_id "$OUT/control_start"

for L in 300 1000 3000; do
  for mode in static adaptive; do
    echo "== L=$L mode=$mode"
    QUERIES_PER_SEGMENT=$L python3 scripts/adaptive.py "$mode" 3 | tee "$OUT/L${L}_${mode}.log"
    mv "results/day4_${mode}" "$OUT/L${L}_${mode}"
  done
done

echo "== control (end): id, 3 repeats"
./scripts/run_config.sh id 3
mv results/day3_id "$OUT/control_end"

echo "Session complete: $OUT"
