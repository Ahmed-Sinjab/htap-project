# Adaptive grouping: method

## What is measured

The table `exp.wide` has 144,000 rows: 10 devices, one reading per minute for 10 days, and 50 integer attributes (a1 to a50). Values are uniform in [-100, 100].

The workload has three scan segments, run in order:

- Segment A filters on `a1` and reads `a2` to `a5`.
- Segment B filters on `a20` and reads `a21` to `a24`.
- Segment C filters on `a40` and reads `a41` to `a44`.

Each query selects about a quarter of the rows (`attribute < -50`) and returns a count, so the timing covers server work only.

## The adaptive rule

The tool records the filter attribute of each query. When the last ten queries all filter on the same attribute, and that attribute differs from the current grouping, the tool changes the table's `segmentby` setting to that attribute. After a switch, the window is cleared, so the next switch needs ten new queries.

## The rewrite

Changing `segmentby` affects only chunks compressed afterwards. The tool therefore rewrites every chunk with `compress_chunk(..., recompress => true)`, then runs `VACUUM ANALYZE` and `CHECKPOINT`. The rewrite takes about 2.2 seconds for this table, and the maintenance about 0.27 seconds, so each switch costs about 2.4 seconds in total.

## Difference from the paper

The paper's Algorithm 1 clusters recent queries with online k-means, then builds tiles from the cluster centres. Our tool uses a fixed rule: ten consecutive queries on one attribute. This is a simplification. It handles a workload that changes phase cleanly, but not a mixed workload where queries alternate between attributes. TimescaleDB also groups whole rows by a field, not individual attributes, so the mechanism differs from the paper's tiles even where the idea is similar.

## Validation

In the final session, every adaptive query in the steady state ran under the grouping its segment needed (0 mismatches of 180). The switches occurred at the predicted points (sequence numbers 10, 40, 70 in the first round).
