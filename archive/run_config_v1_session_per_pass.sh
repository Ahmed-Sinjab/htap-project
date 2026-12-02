#!/usr/bin/env bash
# Day 3: measure the scan workload for one columnstore segmentby setting.
#
# Usage: ./scripts/run_config.sh <segmentby column> [repeats]
# Example: ./scripts/run_config.sh id 5
#
# Each repeat:
#   1. regenerate the table (fresh state)
#   2. set columnstore with the chosen segmentby, convert every chunk (timed)
#   3. VACUUM ANALYZE and CHECKPOINT
#   4. 3 warm-up passes (not recorded), then 6 recorded passes
# Output: results/day3_<column>/ with pooled.csv, conversion_times.csv,
#         summary.csv and histogram.png

set -euo pipefail
cd "$(dirname "$0")/.."

SEG="${1:?usage: run_config.sh <segmentby column> [repeats]}"
N="${2:-5}"
WARMUP=3
KEEP=6
TOTAL=$((WARMUP + KEEP))
OUTDIR="results/day3_${SEG}"
POOL="$OUTDIR/pooled.csv"
CONV="$OUTDIR/conversion_times.csv"
TMP="$OUTDIR/pass.tmp"

mkdir -p "$OUTDIR"
echo "repeat,pass,segment,ms" > "$POOL"
echo "repeat,conversion_seconds" > "$CONV"

for i in $(seq 1 "$N"); do
  echo "--- repeat $i of $N (segmentby=$SEG) ---"

  docker exec -i tsdb psql -U postgres -q < sql/generate_data.sql > /dev/null

  # Set the columnstore with the chosen segmentby, then convert every chunk. Time it.
  START="$(date +%s.%N)"
  docker exec -i tsdb psql -U postgres -q -c "ALTER TABLE exp.wide SET (timescaledb.enable_columnstore = true, timescaledb.segmentby = '$SEG', timescaledb.orderby = 'time DESC');" > /dev/null
  docker exec -i tsdb psql -U postgres -q < sql/convert_all.sql > /dev/null
  END="$(date +%s.%N)"
  awk -v r="$i" -v s="$START" -v e="$END" 'BEGIN{print r "," (e - s)}' >> "$CONV"

  docker exec -i tsdb psql -U postgres -q -c "VACUUM ANALYZE exp.wide;"
  docker exec -i tsdb psql -U postgres -q -c "CHECKPOINT;"

  for pass in $(seq 1 "$TOTAL"); do
    docker exec -i tsdb psql -U postgres -At < sql/workload_run.sql \
      | grep '^Time:' | awk '{print $2}' > "$TMP"
    if [ "$pass" -gt "$WARMUP" ]; then
      awk -v r="$i" -v p="$pass" 'BEGIN{split("A B C", s, " ")} {print r "," p "," s[NR] "," $1}' "$TMP" >> "$POOL"
    fi
  done
done

rm -f "$TMP"
python3 scripts/plot_histogram.py "$POOL" "$OUTDIR"
echo "Done. Results in $OUTDIR"
