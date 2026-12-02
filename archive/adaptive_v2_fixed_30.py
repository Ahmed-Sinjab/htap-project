#!/usr/bin/env python3
"""Adaptive tool for the scan workload (v2: one persistent psql session).

Usage:
  python3 scripts/adaptive.py static   [rounds]   # segmentby fixed at id
  python3 scripts/adaptive.py adaptive [rounds]   # segmentby follows the workload

All queries, switches and maintenance go through ONE psql process. The v1 tool
opened a new connection for every query, which added about 25 ms to each scan
(Day 4 finding), so v2 times the server work only.

Output: results/day4_<mode>/queries.csv (every query)
        results/day4_<mode>/events.csv (every switch)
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
MAINTAIN_AFTER_SWITCH = True   # VACUUM ANALYZE and CHECKPOINT after each switch
OUT = f"results/day4_{MODE}"
SENTINEL = "__END_OF_RESULT__"

# name, filter column, aggregate over the projected columns
SEGMENTS = [
    ("A", "a1",  "count(a2) + count(a3) + count(a4) + count(a5)"),
    ("B", "a20", "count(a21) + count(a22) + count(a23) + count(a24)"),
    ("C", "a40", "count(a41) + count(a42) + count(a43) + count(a44)"),
]

TIME_RE = re.compile(r"^Time: ([\d.]+) ms")


class Session:
    """One long-lived psql process. Send SQL, read output up to a sentinel."""

    def __init__(self, err_path):
        self.err = open(err_path, "w")
        self.p = subprocess.Popen(
            ["docker", "exec", "-i", "tsdb", "psql", "-U", "postgres", "-At"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=self.err, text=True, bufsize=1)
        self.write("\\timing on")

    def write(self, text):
        self.p.stdin.write(text + "\n")
        self.p.stdin.flush()

    def run(self, sql):
        """Send SQL, wait for the sentinel, return the Time values printed (ms)."""
        self.write(sql)
        self.write(f"\\echo {SENTINEL}")
        times = []
        while True:
            line = self.p.stdout.readline()
            if line == "":
                raise SystemExit(f"psql session ended unexpectedly; see {self.err.name}")
            line = line.rstrip("\n")
            if line == SENTINEL:
                return times
            m = TIME_RE.match(line)
            if m:
                times.append(float(m.group(1)))

    def close(self):
        self.write("\\q")
        self.p.wait()
        self.err.close()


def read(path):
    with open(path) as f:
        return f.read()


def decide(recent, current):
    """Return the new segmentby column, or None if no switch is due."""
    if len(recent) < WINDOW:
        return None
    column, count = Counter(recent).most_common(1)[0]
    if count == WINDOW and column != current:
        return column
    return None


def switch(s, new):
    """Change segmentby, rewrite every chunk, then maintain. Return both times."""
    t0 = time.perf_counter()
    s.run(f"ALTER TABLE exp.wide SET (timescaledb.segmentby = '{new}');")
    s.run(read("sql/recompress_all.sql"))
    rewrite = time.perf_counter() - t0

    maintain = 0.0
    if MAINTAIN_AFTER_SWITCH:
        t1 = time.perf_counter()
        s.run("VACUUM ANALYZE exp.wide;")
        s.run("CHECKPOINT;")
        maintain = time.perf_counter() - t1
    return rewrite, maintain


def main():
    os.makedirs(OUT, exist_ok=True)
    s = Session(f"{OUT}/psql_errors.log")

    # Fresh table, columnstore on, initial grouping, every chunk converted
    s.run(read("sql/generate_data.sql"))
    s.run(f"ALTER TABLE exp.wide SET (timescaledb.enable_columnstore = true, "
          f"timescaledb.segmentby = '{INITIAL}', timescaledb.orderby = 'time DESC');")
    s.run(read("sql/convert_all.sql"))
    s.run("VACUUM ANALYZE exp.wide;")
    s.run("CHECKPOINT;")

    current = INITIAL
    recent = deque(maxlen=WINDOW)
    seq = 0

    with open(f"{OUT}/queries.csv", "w", newline="") as qf, \
         open(f"{OUT}/events.csv", "w", newline="") as ef:
        qw = csv.writer(qf)
        ew = csv.writer(ef)
        qw.writerow(["round", "seq", "segment", "where_attr", "ms", "segmentby"])
        ew.writerow(["seq", "action", "from", "to", "rewrite_seconds", "maintain_seconds"])

        for rnd in range(1, ROUNDS + 1):
            for name, attr, expr in SEGMENTS:
                for _ in range(QUERIES_PER_SEGMENT):
                    seq += 1
                    times = s.run(
                        f"\\o /dev/null\n"
                        f"SELECT {expr} FROM exp.wide WHERE {attr} < -50;\n"
                        f"\\o")
                    if len(times) != 1:
                        raise SystemExit(f"expected one timing at seq {seq}, got {times}")
                    ms = times[0]
                    qw.writerow([rnd, seq, name, attr, f"{ms:.3f}", current])

                    if MODE == "adaptive":
                        recent.append(attr)
                        new = decide(recent, current)
                        if new:
                            rewrite, maintain = switch(s, new)
                            ew.writerow([seq, "switch", current, new,
                                         f"{rewrite:.3f}", f"{maintain:.3f}"])
                            print(f"seq {seq}: switched {current} -> {new} "
                                  f"(rewrite {rewrite:.2f} s, maintain {maintain:.2f} s)")
                            current = new
                            recent.clear()

    s.close()
    print(f"Done: {seq} queries. Results in {OUT}")


if __name__ == "__main__":
    main()
