# Day 2: Scan timings, baseline (row-oriented, uncompressed table)

Source: results/scan_timings_20261129_145229.csv
Protocol: scripts/run_scans.sh (regenerate, VACUUM ANALYZE, CHECKPOINT,
3 warm-up passes, 6 recorded passes). Timing via count() aggregates
(server-side work; see decisions.md).

| Segment | Filter | Projected | Median (ms) | Range (ms) |
|---|---|---|---|---|
| A | a1 < -50 | a2 to a5   | 33.1 | 28.9 to 38.8 |
| B | a20 < -50 | a21 to a24 | 30.2 | 20.5 to 43.5 |
| C | a40 < -50 | a41 to a44 | 26.9 | 26.6 to 29.5 |

Notes:
- Segment B is bimodal (about 21-23 ms and 37-44 ms) with no trend across
  passes. Cause not identified; likely host background activity.
- Segment A drifts downward across passes; warm-up may be incomplete.
- Segments are not compared with each other. All read the same number of
  rows at the same selectivity on a row layout, so differences are noise.
