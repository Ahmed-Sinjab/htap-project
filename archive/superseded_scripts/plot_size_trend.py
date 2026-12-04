#!/usr/bin/env python3
"""Percent change in median time, a1 grouping relative to id, at three table sizes.

Negative = faster under a1. Writes results/figures/fig_size_trend.png.
14,400 rows has one chunk; 144,000 has 10; 1.44 million has 100.
"""
import csv
import glob
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FIG = "results/figures"
os.makedirs(FIG, exist_ok=True)
SEGS = ["A", "B", "C"]
FILTER = {"A": "a1", "B": "a20", "C": "a40"}
ROWS = [14400, 144000, 1440000]


def summary(path):
    return {r["segment"]: float(r["median_ms"]) for r in csv.DictReader(open(path))}


session = sorted(glob.glob("results/session_*/"))[-1]
pairs = [
    (summary("results/tiny_config_id/summary.csv"), summary("results/tiny_config_a1/summary.csv")),
    (summary(session + "control_start/summary.csv"), summary(session + "config_a1/summary.csv")),
    (summary("results/medium_config_id/summary.csv"), summary("results/medium_config_a1/summary.csv")),
]
change = {s: [100 * (a1[s] - idd[s]) / idd[s] for idd, a1 in pairs] for s in SEGS}
for s in SEGS:
    print(f"Segment {s} ({FILTER[s]}): " +
          ", ".join(f"{r:,} rows {v:+.0f}%" for r, v in zip(ROWS, change[s])))

fig, ax = plt.subplots(figsize=(7, 4.4))
styles = {"A": ("o-", "#1f77b4"), "B": ("s--", "#ff7f0e"), "C": ("^--", "#2ca02c")}
for s in SEGS:
    marker, colour = styles[s]
    ax.plot(ROWS, change[s], marker, color=colour, label=f"Segment {s} (filter {FILTER[s]})")
    for r, v in zip(ROWS, change[s]):
        ax.annotate(f"{v:+.0f}%", (r, v), textcoords="offset points",
                    xytext=(0, 7), ha="center", fontsize=8)
ax.axhline(0, color="black", lw=0.8)
ax.set_xscale("log")
ax.set_xticks(ROWS)
ax.set_xticklabels(["14,400\n(1 chunk)", "144,000\n(10 chunks)", "1.44 million\n(100 chunks)"])
ax.set_ylabel("change in median time, a1 vs id (%)")
ax.set_xlabel("table size, rows (log scale)")
ax.set_title("Grouping by a1: the gain on Scan A falls and reverses as the table grows")
ax.legend(fontsize=8)
ax.grid(True, which="both", alpha=0.3)
fig.tight_layout()
fig.savefig(f"{FIG}/fig_size_trend.png", dpi=150)
plt.close(fig)
print(f"Saved {FIG}/fig_size_trend.png")
