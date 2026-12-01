#!/usr/bin/env python3
"""Total time (queries + switching) for static vs adaptive at each segment length.

Usage: python3 scripts/analyse_sweep.py
Reads results/sweep/L<length>_<mode>/. Writes results/sweep/summary.csv and sweep_plot.png.
"""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "results/sweep"
LENGTHS = [30, 100, 300, 1000]
ROUNDS = 3


def totals(folder, expected_queries):
    query_s = 0.0
    n = 0
    for r in csv.DictReader(open(f"{folder}/queries.csv")):
        query_s += float(r["ms"]) / 1000
        n += 1
    switch_s = 0.0
    switches = 0
    ev = f"{folder}/events.csv"
    if os.path.exists(ev):
        for r in csv.DictReader(open(ev)):
            switch_s += float(r["rewrite_seconds"]) + float(r["maintain_seconds"])
            switches += 1
    if n != expected_queries:
        print(f"WARNING: {folder} has {n} queries, expected {expected_queries}")
    return query_s, switch_s, query_s + switch_s, switches


rows = []
print(f"{'L':>6} {'static_s':>10} {'adaptive_s':>11} {'query_s':>9} "
      f"{'switch_s':>9} {'switches':>9} {'winner':>9}")
for L in LENGTHS:
    expected = ROUNDS * 3 * L
    sq, ss, stot, _ = totals(f"{OUT}/L{L}_static", expected)
    aq, asw, atot, na = totals(f"{OUT}/L{L}_adaptive", expected)
    winner = "adaptive" if atot < stot else "static"
    print(f"{L:>6} {stot:>10.2f} {atot:>11.2f} {aq:>9.2f} {asw:>9.2f} {na:>9} {winner:>9}")
    rows.append((L, stot, atot, aq, asw, na))

crossover = next((L for L, st, at, *_ in rows if at < st), None)
print()
print(f"Crossover (first length where adaptive wins): {crossover if crossover else 'none in tested range'}")

with open(f"{OUT}/summary.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["segment_length", "static_total_s", "adaptive_total_s",
                "adaptive_query_s", "adaptive_switch_s", "adaptive_switches"])
    w.writerows(rows)

Ls = [r[0] for r in rows]
plt.figure(figsize=(6, 4))
plt.plot(Ls, [r[1] for r in rows], "o-", label="static (id fixed)")
plt.plot(Ls, [r[2] for r in rows], "s-", label="adaptive")
plt.xscale("log")
plt.xlabel("queries per segment (log scale)")
plt.ylabel("total time (s)")
plt.title("Static vs adaptive total time by phase length")
plt.legend()
plt.grid(True, which="both", alpha=0.3)
plt.tight_layout()
plt.savefig(f"{OUT}/sweep_plot.png", dpi=150)
print(f"Saved {OUT}/summary.csv and {OUT}/sweep_plot.png")
