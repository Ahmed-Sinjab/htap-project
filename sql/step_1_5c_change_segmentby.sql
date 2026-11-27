\timing on
ALTER TABLE scratch.t SET (timescaledb.segmentby = 'grp');
\timing off
