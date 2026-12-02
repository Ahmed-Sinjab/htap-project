\timing on
\o /dev/null
-- Method 1: current (returns every matching row to the client)
SELECT a2, a3, a4, a5 FROM exp.wide WHERE a1 < -50;
SELECT a2, a3, a4, a5 FROM exp.wide WHERE a1 < -50;
SELECT a2, a3, a4, a5 FROM exp.wide WHERE a1 < -50;
-- Method 2: count-based (returns one row to the client)
SELECT count(a2) + count(a3) + count(a4) + count(a5) FROM exp.wide WHERE a1 < -50;
SELECT count(a2) + count(a3) + count(a4) + count(a5) FROM exp.wide WHERE a1 < -50;
SELECT count(a2) + count(a3) + count(a4) + count(a5) FROM exp.wide WHERE a1 < -50;
\o
\timing off
