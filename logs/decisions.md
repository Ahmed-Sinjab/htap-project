Small dataset checksum (md5): f61bdbc6fea6cd3a2975f52b3a387d64
Small dataset checksum (md5): f61bdbc6fea6cd3a2975f52b3a387d64

## 2026-11-29: Five-repeat baseline (static scan workload)

Run: results/histogram_20261129_151010/ (histogram_runs.sh 5, n=30 per segment)
Per-repeat medians (ms), A / B / C:
  1: 32.2 / 22.4 / 28.4
  2: 27.5 / 20.1 / 24.6
  3: 30.2 / 21.0 / 25.9
  4: 30.3 / 21.2 / 27.1
  5: 31.2 / 21.7 / 27.1

Pooled medians (ms): A 30.4, B 21.1, C 26.5. Stdev 1.4 to 2.1 ms.
No repeat met the disturbed-repeat rule (B median >20% above the others).
No repeats excluded. This is the baseline for the Day 3 static comparison.

## 2026-11-30: Day 3 configurations and go/no-go rule (written before running)

Configurations (columnstore, orderby time DESC, same data and protocol):
- id: segmentby = id (device). The static choice a DBA would make.
- a1: segmentby = a1. Matches the filter in Scan A.

Reference: the uncompressed row layout from Day 2 (Scan A median 30.4 ms).

Go/no-go rule: proceed to the adaptive tool only if the Scan A median with
segmentby = a1 is at least 10% lower than with segmentby = id, and the
difference is larger than the combined spread of the two runs. Otherwise
stop and revisit the design with the group.

Expected, not yet tested: Scans B and C filter on a20 and a40, so segmentby = a1
should not help them.
