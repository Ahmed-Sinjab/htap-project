#!/usr/bin/env bash
# Measure the scan workload for one columnstore segmentby setting (v2).
#
# Usage: ./scripts/run_config.sh <segmentby column> [repeats]
#
# v2: all passes for one repeat run in ONE psql session. Only the first query
# of the session pays connection overhead, and that query is in the warm-up.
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
TMP="$OUTDIR/timings.tmp"
SQL="$OUTDIR/passes.tmp.sql"

mkdir -p "$OUTDIR"
echo "repeat,pass,segment,ms" > "$POOL"
echo "repeat,conversion_seconds" > "$CONV"

for i in $(seq 1 "$N"); do
  echo "--- repeat $i of $N (segmentby=$SEG) ---"

  docker exec -i tsdb psql -U postgres -q < ${DATA_SQL:-sql/generate_data.sql} > /dev/null

  START="$(date +%s.%N)"
  docker exec -i tsdb psql -U postgres -q -c "ALTER TABLE exp.wide SET (timescaledb.enable_columnstore = true, timescaledb.segmentby = '$SEG', timescaledb.orderby = 'time DESC');" > /dev/null
  docker exec -i tsdb psql -U postgres -q < sql/convert_all.sql > /dev/null
  END="$(date +%s.%N)"
  awk -v r="$i" -v s="$START" -v e="$END" 'BEGIN{print r "," (e - s)}' >> "$CONV"

  docker exec -i tsdb psql -U postgres -q -c "VACUUM ANALYZE exp.wide;"
  docker exec -i tsdb psql -U postgres -q -c "CHECKPOINT;"

  # Build one script with every pass, then run it in a single session
  : > "$SQL"
  for pass in $(seq 1 "$TOTAL"); do cat sql/workload_run.sql >> "$SQL"; done
  docker exec -i tsdb psql -U postgres -At < "$SQL" | grep '^Time:' | awk '{print $2}' > "$TMP"

  # Lines come in groups of three (A, B, C) per pass; keep passes after warm-up
  awk -v r="$i" -v w="$WARMUP" 'BEGIN{split("A B C", s, " ")}
    { p = int((NR-1)/3) + 1; if (p > w) print r "," p "," s[(NR-1)%3+1] "," $1 }' "$TMP" >> "$POOL"
done

rm -f "$TMP" "$SQL"
python3 scripts/plot_histogram.py "$POOL" "$OUTDIR"
echo "Done. Results in $OUTDIR"
