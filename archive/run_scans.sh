#!/usr/bin/env bash
# Fixed measurement protocol for the scan segments.
#
# Steps:
#   1. Regenerate the table so every run starts from identical data.
#   2. VACUUM ANALYZE and CHECKPOINT so background work finishes first.
#   3. Run WARMUP untimed passes so the cache and page state settle.
#   4. Run KEEP timed passes and record each segment's time.
#
# Output: results/scan_timings_<timestamp>.csv with columns pass,segment,ms

set -euo pipefail
cd "$(dirname "$0")/.."

WARMUP=3          # untimed passes to let the system settle
KEEP=6            # timed passes recorded
TOTAL=$((WARMUP + KEEP))
OUT="results/scan_timings_$(date +%Y%m%d_%H%M%S).csv"
TMP="$(mktemp)"

echo "Regenerating table..."
docker exec -i tsdb psql -U postgres -q < sql/generate_data.sql > /dev/null

echo "Settling background work..."
docker exec -i tsdb psql -U postgres -q -c "VACUUM ANALYZE exp.wide;"
docker exec -i tsdb psql -U postgres -q -c "CHECKPOINT;"

echo "pass,segment,ms" > "$OUT"

for pass in $(seq 1 "$TOTAL"); do
  # Run the three timed scans and extract the three Time: values, in order
  docker exec -i tsdb psql -U postgres -At < sql/workload_run.sql \
    | grep '^Time:' | awk '{print $2}' > "$TMP"

  # Keep only passes after the warm-up period
  if [ "$pass" -gt "$WARMUP" ]; then
    awk -v p="$pass" 'BEGIN{split("A B C", s, " ")} {print p","s[NR]","$1}' "$TMP" >> "$OUT"
  fi
  echo "pass $pass done"
done

rm -f "$TMP"
echo "Wrote $OUT"
