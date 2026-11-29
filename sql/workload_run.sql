\timing on
\o /dev/null
SELECT a2, a3, a4, a5 FROM exp.wide WHERE a1 < -50;
SELECT a21, a22, a23, a24 FROM exp.wide WHERE a20 < -50;
SELECT a41, a42, a43, a44 FROM exp.wide WHERE a40 < -50;
\o
\timing off
