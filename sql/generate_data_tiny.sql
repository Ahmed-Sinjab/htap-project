-- Day 2: data generator for the experiments
-- Usage: docker exec -i tsdb psql -U postgres < sql/generate_data.sql
-- Same seed and same start date produce identical data on every run.
-- Output: 10 days x 1440 minutes x 10 devices = 144,000 rows, 50 attributes.

CREATE SCHEMA IF NOT EXISTS exp;
DROP TABLE IF EXISTS exp.wide;

CREATE TABLE exp.wide (
    time  TIMESTAMPTZ NOT NULL,
    id    INT NOT NULL,
    a1 INT, a2 INT, a3 INT, a4 INT, a5 INT,
    a6 INT, a7 INT, a8 INT, a9 INT, a10 INT,
    a11 INT, a12 INT, a13 INT, a14 INT, a15 INT,
    a16 INT, a17 INT, a18 INT, a19 INT, a20 INT,
    a21 INT, a22 INT, a23 INT, a24 INT, a25 INT,
    a26 INT, a27 INT, a28 INT, a29 INT, a30 INT,
    a31 INT, a32 INT, a33 INT, a34 INT, a35 INT,
    a36 INT, a37 INT, a38 INT, a39 INT, a40 INT,
    a41 INT, a42 INT, a43 INT, a44 INT, a45 INT,
    a46 INT, a47 INT, a48 INT, a49 INT, a50 INT
);

SELECT create_hypertable('exp.wide', 'time',
    chunk_time_interval => INTERVAL '1 day',
    if_not_exists => TRUE);

-- Fixed seed: same data every run
SELECT setseed(0.42);

-- One row per device per minute, with 50 random attributes each
INSERT INTO exp.wide
SELECT
    t AS time,
    d AS id,
    (random()*200-100)::int AS a1,
    (random()*200-100)::int AS a2,
    (random()*200-100)::int AS a3,
    (random()*200-100)::int AS a4,
    (random()*200-100)::int AS a5,
    (random()*200-100)::int AS a6,
    (random()*200-100)::int AS a7,
    (random()*200-100)::int AS a8,
    (random()*200-100)::int AS a9,
    (random()*200-100)::int AS a10,
    (random()*200-100)::int AS a11,
    (random()*200-100)::int AS a12,
    (random()*200-100)::int AS a13,
    (random()*200-100)::int AS a14,
    (random()*200-100)::int AS a15,
    (random()*200-100)::int AS a16,
    (random()*200-100)::int AS a17,
    (random()*200-100)::int AS a18,
    (random()*200-100)::int AS a19,
    (random()*200-100)::int AS a20,
    (random()*200-100)::int AS a21,
    (random()*200-100)::int AS a22,
    (random()*200-100)::int AS a23,
    (random()*200-100)::int AS a24,
    (random()*200-100)::int AS a25,
    (random()*200-100)::int AS a26,
    (random()*200-100)::int AS a27,
    (random()*200-100)::int AS a28,
    (random()*200-100)::int AS a29,
    (random()*200-100)::int AS a30,
    (random()*200-100)::int AS a31,
    (random()*200-100)::int AS a32,
    (random()*200-100)::int AS a33,
    (random()*200-100)::int AS a34,
    (random()*200-100)::int AS a35,
    (random()*200-100)::int AS a36,
    (random()*200-100)::int AS a37,
    (random()*200-100)::int AS a38,
    (random()*200-100)::int AS a39,
    (random()*200-100)::int AS a40,
    (random()*200-100)::int AS a41,
    (random()*200-100)::int AS a42,
    (random()*200-100)::int AS a43,
    (random()*200-100)::int AS a44,
    (random()*200-100)::int AS a45,
    (random()*200-100)::int AS a46,
    (random()*200-100)::int AS a47,
    (random()*200-100)::int AS a48,
    (random()*200-100)::int AS a49,
    (random()*200-100)::int AS a50
FROM generate_series(TIMESTAMPTZ '2026-11-17 00:00:00+00',
                     TIMESTAMPTZ '2026-11-17 23:59:00+00',
                     INTERVAL '1 minute') AS t
CROSS JOIN generate_series(0, 9) AS d;

-- Checks
SELECT count(*) AS row_count, min(time), max(time), count(DISTINCT id) AS devices FROM exp.wide;
