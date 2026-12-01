-- Timing runner for the three scan segments (count-based, see decisions.md).
-- Returns one row per query to the client, so transfer time is negligible.
-- Output of each query is discarded; only the Time: lines are kept.
\timing on
\o /dev/null
-- Segment A: filter a1, read a2 to a5
SELECT count(a2) + count(a3) + count(a4) + count(a5) FROM exp.wide WHERE a1 < -50;
-- Segment B: filter a20, read a21 to a24
SELECT count(a21) + count(a22) + count(a23) + count(a24) FROM exp.wide WHERE a20 < -50;
-- Segment C: filter a40, read a41 to a44
SELECT count(a41) + count(a42) + count(a43) + count(a44) FROM exp.wide WHERE a40 < -50;
\o
\timing off
