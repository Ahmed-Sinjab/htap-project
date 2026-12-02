-- Step 1.4: small hypertable smoke test (TimescaleDB 2.32.1)
CREATE SCHEMA IF NOT EXISTS scratch;
DROP TABLE IF EXISTS scratch.t;

CREATE TABLE scratch.t (
    time  TIMESTAMPTZ NOT NULL,   -- partitioning column
    dev   INT NOT NULL,           -- device ID 0-9 (candidate segmentby)
    grp   INT NOT NULL,           -- group ID 0-4 (candidate segmentby)
    v1    INT,                    -- random value in [-100, 100]
    v2    INT                     -- random value in [-100, 100]
);

SELECT create_hypertable('scratch.t', 'time',
    chunk_time_interval => INTERVAL '1 day');

-- Fixed seed so every run produces identical data
SELECT setseed(0.42);

-- One row per minute for 10 days: 10 * 1440 = 14,400 rows
-- dev and grp are random per row, so the data has no sorted structure
INSERT INTO scratch.t (time, dev, grp, v1, v2)
SELECT
    t,
    (random() * 9)::int,
    (random() * 4)::int,
    (random() * 200 - 100)::int,
    (random() * 200 - 100)::int
FROM generate_series(
    TIMESTAMPTZ '2026-11-17 00:00:00+00',
    TIMESTAMPTZ '2026-11-26 23:59:00+00',
    INTERVAL '1 minute'
) AS t;

-- Checks
SELECT count(*) AS row_count, min(time), max(time) FROM scratch.t;
SELECT show_chunks('scratch.t');
