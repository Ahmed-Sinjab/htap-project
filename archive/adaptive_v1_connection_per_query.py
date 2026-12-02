#!/usr/bin/env python3
"""Day 4: simplified adaptive tool for the scan workload.

Usage:
  python3 scripts/adaptive.py static   [rounds]   # segmentby fixed at id
  python3 scripts/adaptive.py adaptive [rounds]   # segmentby follows the workload

Workload: segments A, B, C in order, 30 queries each, repeated `rounds` times.
Output: results/day4_<mode>/queries.csv (every query) and events.csv (switches).
"""
import csv
import os
import re
import subprocess
import sys
import time
from collections import Counter, deque

MODE = sys.argv[1]
ROUNDS = int(sys.argv[2]) if len(sys.argv) > 2 else 3
INITIAL = "id"
WINDOW = 10
QUERIES_PER_SEGMENT = 30
OUT = f"results/day4_{MODE}"

# name, filter column, aggregate over the projected columns
SEGMENTS = [
    ("A", "a1",  "count(a2) + count(a3) + count(a4) + count(a5)"),
    ("B", "a20", "count(a21) + count(a22) + count(a23) + count(a24)"),
    ("C", "a40", "count(a41) + count(a42) + count(a43) + count(a44)"),
]

TIME_RE = re.compile(r"Time: ([\d.]+) ms")


def psql(sql):
    """Run SQL in the container, stop on the first error, return stdout."""
    p = subprocess.run(
        ["docker", "exec", "-i", "tsdb", "psql", "-U", "postgres",
         "-At", "-v", "ON_ERROR_STOP=1"],
        input=sql, text=True, capture_output=True)
    if p.returncode != 0:
        raise SystemExit(f"psql failed:\n{p.stderr}")
    return p.stdout


def run_query(expr, attr):
    """Time one scan on the server, the same way workload_run.sql does."""
    sql = (
        "\\timing on\n\\o /dev/null\n"
        f"SELECT {expr} FROM exp.wide WHERE {attr} < -50;\n"
        "\\o\n\\timing off\n"
    )
    match = TIME_RE.search(psql(sql))
    return float(match.group(1))


def decide(recent, current):
    """Return the new segmentby column, or None if no switch is due."""
    if len(recent) < WINDOW:
        return None
    column, count = Counter(recent).most_common(1)[0]
    if count == WINDOW and column != current:
        return column
    return None


def switch(new):
    """Change segmentby and rewrite every chunk. Return the seconds it took."""
    start = time.perf_counter()
    psql(f"ALTER TABLE exp.wide SET (timescaledb.segmentby = '{new}');")
    psql(open("sql/recompress_all.sql").read())
    return time.perf_counter() - start


def main():
    os.makedirs(OUT, exist_ok=True)

    # Fresh table, columnstore on, initial grouping, every chunk converted
    psql(open("sql/generate_data.sql").read())
    psql(f"ALTER TABLE exp.wide SET (timescaledb.enable_columnstore = true, "
         f"timescaledb.segmentby = '{INITIAL}', timescaledb.orderby = 'time DESC');")
    psql(open("sql/convert_all.sql").read())
    psql("VACUUM ANALYZE exp.wide;")
    psql("CHECKPOINT;")

    current = INITIAL
    recent = deque(maxlen=WINDOW)
    seq = 0

    with open(f"{OUT}/queries.csv", "w", newline="") as qf, \
         open(f"{OUT}/events.csv", "w", newline="") as ef:
        qw = csv.writer(qf)
        ew = csv.writer(ef)
        qw.writerow(["round", "seq", "segment", "where_attr", "ms", "segmentby"])
        ew.writerow(["seq", "action", "from", "to", "seconds"])

        for rnd in range(1, ROUNDS + 1):
            for name, attr, expr in SEGMENTS:
                for _ in range(QUERIES_PER_SEGMENT):
                    seq += 1
                    ms = run_query(expr, attr)
                    qw.writerow([rnd, seq, name, attr, f"{ms:.3f}", current])

                    if MODE == "adaptive":
                        recent.append(attr)
                        new = decide(recent, current)
                        if new:
                            seconds = switch(new)
                            ew.writerow([seq, "switch", current, new, f"{seconds:.3f}"])
                            print(f"seq {seq}: switched {current} -> {new} "
                                  f"({seconds:.2f} s)")
                            current = new
                            recent.clear()

    print(f"Done: {seq} queries. Results in {OUT}")


if __name__ == "__main__":
    main()
