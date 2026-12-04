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

## 2026-12-01: Day 4 adaptive tool design (written before running)

Design (simplified from the paper's Algorithm 1):
- Monitor: records the WHERE column of every query.
- Decision: switch segmentby to a column only when the last 10 queries all filter on it.
- Action: set the new segmentby, then rewrite every chunk (compress_chunk with recompress => true), timed. The setting alone affects only new data (Day 1).
- After a switch, the window is cleared, so the next switch needs 10 new queries.
- Initial grouping: id, the static DBA choice.

Known costs: a lag of up to 10 queries before a switch, and no clustering over
mixed workloads (the paper's k-means handles that case).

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
run_config.sh opens one session per pass, so Scan A (always first) includes this overhead.
Scans B and C (later in the session) do not.

Steady-state evidence: id grouping Scan A about 11.5 ms (v1 harness, seq 2 to 10);
a1 grouping Scan A about 4.5 to 5.7 ms (a_check, five repeats, same result value 143244).

Consequence: Day 3 Scan A figures (70, 37, 31 ms) include about 25 ms of overhead.
The real a1 gain is about 60%, not 16%. GO decision unchanged.
Adaptive v1 results (connection per query) are invalid for every segment.
New: first Scan A query after a rewrite took 35 ms (cold cache), then about 5 ms.

Action: run_config.sh changed to use one psql session per configuration.
All reported results will be rerun with the fixed runner, in one session.

## 2026-12-01: Segment-length sweep result

Crossover at 300 queries per segment (static 31.4 s, adaptive 31.2 s). Inside the
predicted 100 to 300 range, at its upper edge. Prediction written before running.
Switching cost fixed at about 22 s across all lengths (9 switches, about 2.4 s each).
Static total at 1000: 104.4 s; adaptive 48.7 s.
The 280-query break-even in the prediction used the Scan A gain only. Adaptive
gains on all three segments once switched, so the effective saving is higher
and the crossover falls earlier.

## 2026-12-01: Segment-length sweep result

Crossover at 300 queries per segment (static 31.4 s, adaptive 31.2 s). Inside the
predicted 100 to 300 range, at its upper edge. Prediction written before running.
Switching cost fixed at about 22 s across all lengths (9 switches, about 2.4 s each).
Static total at 1000: 104.4 s; adaptive 48.7 s.
The 280-query break-even in the prediction used the Scan A gain only. Adaptive
gains on all three segments once switched, so the effective saving is higher
and the crossover falls earlier.

## 2026-12-01: Day 4 close-out

Adaptive tool v2 (one psql session). One-round test switched at seq 10, 40, 70 as predicted.
Switch cost about 2.4 s per switch (rewrite about 2.2 s, maintenance about 0.27 s).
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

## 2026-12-01: Medium-size finding (1.44M rows): the per-query advantage did not hold

Observations (one run, 3 rounds each, 30 queries per segment):
- Switch cost scaled linearly: about 2.5 s at 144k rows, about 24 s at 1.44M rows (rewrite about 21 s, maintenance about 2.7 s).
- Adaptive steady-state per query: A 69.6 ms, B 69.6 ms, C 67.2 ms.
- Static steady-state per query: A 56.3 ms, B 56.1 ms, C 56.5 ms (no switches).
- Medium totals: static 15.5 s, adaptive 233.9 s (213.2 s of it switching).
- Check: the table left by the adaptive run was 192 MB, all 100 chunks grouped by a40.
  A fresh medium table grouped by a1 was also 192 MB, with steady-state Scan A about 70 ms.
  So the adaptive run did not leave dead space or mixed groupings.

Prediction (written before running): H2 holds, crossover moves above 300 queries per segment.
Result: the prediction was wrong in an unexpected way. Switch cost scaled linearly as
expected, but the per-query advantage of grouping by the filter attribute disappeared.

What this does and does not show:
- The crossover of 300 queries per segment holds only for 144,000 rows.
- The medium per-query comparison is not yet like-for-like: no fresh medium `id` measurement
  under the same protocol exists yet. The statement "the grouping gain disappears at this size"
  is provisional.
- Possible cause, not tested: at larger sizes, a query on compressed data decompresses more
  batches, which cancels the skipping benefit.

Next checks (not yet run): fresh medium `id` and `a1` under the full five-repeat protocol.

## 2026-12-03: 14,400-row phase-length sweep (prediction written before running)

Table: one chunk, 14,400 rows. Static and adaptive at phase lengths 30, 100, 300, 1000; 3 rounds.

Per-query timings are near the harness noise floor (about 0.5 ms), so absolute totals are small.
Prediction: adaptive is at or above static at every phase length. The per-query gain on
Scan A (about 0.1 ms) is smaller than the loss on Scans B and C (about 0.4 ms each), and
the switching cost on one chunk is small, so the gap is small in seconds rather than large.
