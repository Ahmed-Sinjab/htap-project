#!/usr/bin/env bash
# Final measurement session. Every configuration runs with the fixed code
# (run_config.sh v2, adaptive.py v2), back to back, one sitting.
# Control runs bracket the session so drift during the session is visible.
set -euo pipefail
cd "$(dirname "$0")/.."

SESSION="results/session_$(date +%Y%m%d_%H%M)"
mkdir -p "$SESSION"
echo "Session folder: $SESSION"

echo "== 1/5 control (start): id, 5 repeats"
./scripts/run_config.sh id 5
mv results/day3_id "$SESSION/control_start"

echo "== 2/5 a1 grouping, 5 repeats"
./scripts/run_config.sh a1 5
mv results/day3_a1 "$SESSION/config_a1"

echo "== 3/5 static (id fixed), 3 rounds"
python3 scripts/adaptive.py static 3
mv results/day4_static "$SESSION/static"

echo "== 4/5 adaptive (follows workload), 3 rounds"
python3 scripts/adaptive.py adaptive 3
mv results/day4_adaptive "$SESSION/adaptive"

echo "== 5/5 control (end): id, 3 repeats"
./scripts/run_config.sh id 3
mv results/day3_id "$SESSION/control_end"

echo "Session complete: $SESSION"
