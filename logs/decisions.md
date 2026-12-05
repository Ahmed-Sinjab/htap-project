# Decisions and results log

## Checksums

Method: md5 of the table exported with `COPY (SELECT * FROM exp.wide ORDER BY time, id) TO STDOUT`, piped to `md5sum`.
- Small table (sql/generate_data.sql, 144,000 rows): 69746a93cbe68c9b89bf1f8460eba6c3. Generated twice, identical.
- Medium table (sql/generate_data_medium.sql, 1,440,000 rows): f09fc88725c5db6c3823b88ae17ddeb2. Generated twice, identical.
- Earlier value f61bdbc6fea6cd3a2975f52b3a387d64: its method could not be recovered, so it is not cited.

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
Status: pilot. Not cited in the report except as evidence of drift.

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
Outcome: rule met (see 2026-12-01 connection overhead entry for the corrected numbers).

## 2026-12-01: Day 4 adaptive tool design (written before running)

Design (simplified from the paper's adaptive algorithm [verify wording against the paper]):
- Monitor: records the WHERE column of every query.
- Decision: switch segmentby to a column only when the last 10 queries all filter on it.
- Action: set the new segmentby, then rewrite every chunk (compress_chunk with recompress => true), timed. The setting alone affects only new data (Day 1).
- After a switch, the window is cleared, so the next switch needs 10 new queries.
- Initial grouping: id, the static DBA choice.

Known costs: a lag of up to 10 queries before a switch, and no clustering over
mixed workloads (the paper's clustering handles that case).

Prediction for a 1-round test (segments A, B, C, 30 queries each):
- Switch to a1 at query 10 (inside segment A).
- Switch to a20 at query 40 (inside segment B).
- Switch to a40 at query 70 (inside segment C).

## 2026-12-01: Final measurement session (all results for the report)

Decision: all reported results come from one session, run back to back on the
same machine state. Earlier runs (Day 2 baseline, Day 3 pilot, Day 4 pilot)
are kept in results/pilot/ and cited only as evidence of machine drift.

Evidence of drift: the same Scan A query gave a median of 70 ms, then 65 ms,
then 37 ms in three sessions. Switch cost fell from about 3.1 s to 2.2 s.

Session order: id control (5 repeats), a1 (5 repeats), static (3 rounds),
adaptive (3 rounds), id control again (3 repeats). The two id controls bracket
the session: if they agree, drift during the session was small.

## 2026-12-01: Connection overhead found; Day 3 Scan A numbers corrected

Finding: the first query in each psql session costs about 25 ms extra (single-session
test: 37.6 ms first, 11 to 13 ms after; five sessions: about 37 ms each).
run_config.sh opened one session per pass, so Scan A (always first) included this overhead.
Scans B and C (later in the session) did not.

Steady-state evidence: id grouping Scan A about 11.5 ms (v1 harness, seq 2 to 10);
a1 grouping Scan A about 4.5 to 5.7 ms (a_check, five repeats, same result value 143244).

Consequence: Day 3 Scan A figures (70, 37, 31 ms) included about 25 ms of overhead.
The real a1 gain is about 60%, not 16%. GO decision unchanged.
Adaptive v1 results (connection per query) are invalid for every segment.
New: first Scan A query after a rewrite took 35 ms (cold cache), then about 5 ms.

Action: run_config.sh changed to use one psql session per configuration.
All reported results were rerun with the fixed runner, in one session.

## 2026-12-01: Segment-length sweep result (144,000 rows)

Crossover at 300 queries per segment (static 31.4 s, adaptive 31.2 s). Inside the
predicted 100 to 300 range, at its upper edge. Prediction written before running.
Switching cost about 22 s across all lengths (9 switches, about 2.4 s each).
Static total at 1000: 104.4 s; adaptive 48.7 s.
The 280-query break-even in the prediction used the Scan A gain only. Adaptive
gains on all three segments once switched, so the effective saving is higher
and the crossover falls earlier.
Status: valid. Cited in report section 6.4.

## 2026-12-01: Day 4 close-out

Adaptive tool v2 (one psql session). One-round test switched at seq 10, 40, 70 as predicted.
Switch cost about 2.4 s per switch (rewrite about 2.2 s, maintenance about 0.27 s), 144,000 rows.
Final session: adaptive steady-state about 2.9 ms per scan, static about 11.7 ms.
The earlier "[fill in]" entry from Day 4 is superseded by this one.

## 2026-12-01: Medium-size comparison (prediction written before running)

Data: 100 days, 1,440,000 rows, 100 chunks (10 times the small table).
Static and adaptive, 3 rounds, 30 queries per segment.

Two possible outcomes:
- Linear scaling: switch cost and per-query saving both grow about 10 times,
  so the crossover stays near 300 queries per segment.
- H2 (superlinear rewrite cost): rewrite cost grows faster than query savings,
  so the crossover moves to a higher number of queries per segment.

Prediction: H2 holds. The crossover at medium size is above 300 queries per segment.

## 2026-12-01: Medium pilot (1.44M rows): NOT CITED, superseded

Observed in this pilot, 30 queries per segment, 3 rounds:
- Switch cost about 2.5 s at 144k rows, about 24 s at 1.44M rows (rewrite about 21 s, maintenance about 2.7 s).
- Adaptive steady state: A 69.6 ms, B 69.6 ms, C 67.2 ms.
- Static steady state: A 56.3 ms, B 56.1 ms, C 56.5 ms.
- Totals: static 15.5 s, adaptive 233.9 s (213.2 s of it switching).
- The adaptive table left behind was 192 MB, all 100 chunks grouped by a40. A fresh
  medium table grouped by a1 was also 192 MB, with steady-state Scan A about 70 ms.

Why it is superseded: it is not part of the final medium session, and it had no
same-session id reference. Use the 2026-12-04 pair instead.

## 2026-12-03: Runner fault found; medium controls withdrawn

run_config.sh always built the 144,000-row table and ignored DATA_SQL. A control from
results/medium_session_20261203_2057 (run before the fix at 22:49) therefore measured
the small table. Its control rows are withdrawn. Its static and adaptive rows are valid,
because the adaptive harness read the correct table.
Fix: the runner now reads DATA_SQL. Incomplete sessions 20261203_2017, _2046 and _2242
are archived in archive/incomplete_medium_sessions/.

## 2026-12-03: 1.44M reference value (superseded by 2026-12-04)

Earlier report text gave a 1.44M id reference of about 55 ms, and said the adaptive harness
agreed with it. That value could not be traced to a 1.44M run. The folder results/medium_config_id
held results at 144,000 rows (summary about 11.6 ms). Do not cite the 55 ms value.

## 2026-12-03: 14,400-row phase-length sweep (prediction written before running)

Table: one chunk, 14,400 rows. Static and adaptive at phase lengths 30, 100, 300, 1000; 3 rounds.

Per-query timings are near the harness noise floor (about 0.5 ms), so absolute totals are small.
Prediction: adaptive is at or above static at every phase length. The per-query gain on
Scan A (about 0.1 ms) is smaller than the loss on Scans B and C (about 0.4 ms each), and
the switching cost on one chunk is small, so the gap is small in seconds rather than large.

## 2026-12-04: 14,400-row sweep result

Totals, static / adaptive (s): 30: 0.14 / 2.60; 100: 0.49 / 2.85; 300: 1.44 / 3.63; 1000: 4.74 / 6.27.
Prediction held: adaptive is slower at every length. Gap 2.46 s at 30, 1.53 s at 1000.
Switch cost about 0.27 s per switch (rewrite about 0.22 s, maintenance about 0.06 s).
Status: valid. Cited in report section 6.4a. The 1.53 s gap should be re-checked against results/sweep_tiny before submission.

## 2026-12-03: Window sweep (144,000 rows, 100 queries per segment)

| Window | Switches | Queries on wrong grouping (of 300) | Switching (s) |
|---|---|---|---|
| 5 | 3 | 15 | 8.0 |
| 10 | 3 | 30 | 7.9 |
| 20 | 3 | 60 | 7.7 |
| 40 | 3 | 120 | 7.7 |

Result: the switch lag equals the window. Switching cost is about the same for every window.
Status: valid. Cited in report section 6.6.

## 2026-12-03: Medium phase-length session (1.44M rows)

Session results/medium_session_20261203_2057: static and adaptive only.

| Queries per segment | Static (s) | Adaptive (s) | Switching in adaptive (s) |
|---|---|---|---|
| 300 | 152.3 | 401.1 | 219.0 |
| 1000 | 515.4 | 810.9 | 211.8 |
| 3000 | 1552.9 | 2008.7 | 214.4 |

Result: adaptive is slower at all three lengths. The gap widens as phases get longer.
Cited in report section 6.5. Control rows are not cited (see 2026-12-03 runner entry).
Per-query figures in section 6.5 (about 66 ms and 56 ms) come from this session only.

## 2026-12-04: 1.44M same-session grouping reference

Commands:
    DATA_SQL=sql/generate_data_medium.sql ./scripts/run_config.sh id 3
    DATA_SQL=sql/generate_data_medium.sql ./scripts/run_config.sh a1 3
Output: results/day3_id/ and results/day3_a1/, copied to results/medium_config_id/ and results/medium_config_a1/.
Both runs were made back to back, one after the other, on the same machine state.

Scan medians, ms (A / B / C):

| Grouping | Scan A | Scan B | Scan C |
|---|---|---|---|
| id | 72.8 | 74.3 | 73.4 |
| a1 | 88.6 | 93.9 | 94.6 |
| a1 vs id | 22% slower | 26% slower | 29% slower |

Result: grouping by a1 is slower than grouping by id in all three segments at 1.44M rows.
The reversal reported in section 6.1 is confirmed. The absolute values are higher than the
earlier 55 ms and 68 ms values, which is machine drift between sessions. Only the ratios
are compared across sessions.

Decision: use this pair as the 1.44M grouping result in the report. Earlier absolute
values are superseded, and may appear only as evidence of drift (report section 5.2).
Status: valid. Cited in report section 6.1 and Figure 2 (figure to be regenerated).




## 2026-12-04: 1.44M bracketed grouping session and query plans

Folder: results/medium_bracket_20261205 (the folder name says 05; the runs were on 4 December).
Order: id (id_start), a1, id (id_end), 3 repeats each, back to back.

| Run | Scan A | Scan B | Scan C |
|---|---|---|---|
| id_start | 56.70 | 57.33 | 57.17 |
| a1 | 66.21 | 69.36 | 69.75 |
| id_end | 55.74 | 56.08 | 55.80 |

a1 against the mean of the id runs: 18%, 22% and 23% slower. This is now the main 1.44M
grouping result. The earlier pair (22%, 26%, 29%) is a second observation.

Query plans (one EXPLAIN ANALYZE run each, Scan A): a1 reads about 1.9 times as many buffers
as id at both sizes but scans a typical chunk faster, so batch count alone does not explain
the reversal. At 144k a1 ran serially (4.2 ms) and id used 4 workers (10.7 ms). At 1.44M both
used 7 workers (a1 56.6 ms, id 48.7 ms). The effect of parallelism was not tested.
