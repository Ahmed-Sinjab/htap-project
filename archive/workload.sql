-- Day 2: workload for the experiments
-- Alternating segments; each segment filters on a different attribute.
-- Filter a1 < -50 selects about 25% of rows (values uniform in [-100, 100]).
-- Run only via sql/workload_run.sql (timings, output discarded).

-- Segment A: filter a1, read a2 to a5
SELECT a2, a3, a4, a5 FROM exp.wide WHERE a1 < -50;

-- Segment B: filter a20, read a21 to a24
SELECT a21, a22, a23, a24 FROM exp.wide WHERE a20 < -50;

-- Segment C: filter a40, read a41 to a44
SELECT a41, a42, a43, a44 FROM exp.wide WHERE a40 < -50;

-- Write load: exactly 100 rows (10 minutes x 10 devices), copied into a later time range
INSERT INTO exp.wide
SELECT time + INTERVAL '10 days', id,
       a1, a2, a3, a4, a5, a6, a7, a8, a9, a10,
       a11, a12, a13, a14, a15, a16, a17, a18, a19, a20,
       a21, a22, a23, a24, a25, a26, a27, a28, a29, a30,
       a31, a32, a33, a34, a35, a36, a37, a38, a39, a40,
       a41, a42, a43, a44, a45, a46, a47, a48, a49, a50
FROM exp.wide
WHERE time >= TIMESTAMPTZ '2026-11-17 00:00:00+00'
  AND time <  TIMESTAMPTZ '2026-11-17 00:10:00+00';
