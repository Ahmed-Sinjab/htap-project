#!/usr/bin/env python3
"""Median time per query against table size, one panel per segment (line graph).

Each panel has two lines, id grouping and a1 grouping, across three table sizes on a
log scale. Error bars are standard deviations of the timed passes. Writes
results/figures/fig_size_lines.png.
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
LABELS = ["14,400\n(1 chunk)", "144,000\n(10 chunks)", "1.44 million\n(100 chunks)"]


def summary(path):
    return {r["segment"]: (float(r["median_ms"]), float(r["stdev_ms"]))
            for r in csv.DictReader(open(path))}


session = sorted(glob.glob("results/session_*/"))[-1]
id_by_size = [summary("results/tiny_config_id/summary.csv"),
              summary(session + "control_start/summary.csv"),
              summary("results/medium_config_id/summary.csv")]
a1_by_size = [summary("results/tiny_config_a1/summary.csv"),
              summary(session + "config_a1/summary.csv"),
              summary("results/medium_config_a1/summary.csv")]

fig, axes = plt.subplots(1, 3, figsize=(13, 4.6))
for ax, s in zip(axes, SEGS):
    for data, label, marker, colour in [(id_by_size, "grouped by id", "o-", "#7f7f7f"),
                                        (a1_by_size, f"grouped by {FILTER[s]}", "s-", "#1f77b4")]:
        med = [d[s][0] for d in data]
        err = [d[s][1] for d in data]
        ax.errorbar(ROWS, med, yerr=err, fmt=marker, color=colour, capsize=4, lw=1.8,
                    label=label)
        for r, m in zip(ROWS, med):
            ax.annotate(f"{m:.1f}", (r, m), textcoords="offset points",
                        xytext=(0, 8 if colour == "#1f77b4" else -14),
                        ha="center", fontsize=8, color=colour)
    ax.set_xscale("log")
    ax.set_xticks(ROWS)
    ax.set_xticklabels(LABELS, fontsize=8)
    ax.set_title(f"Segment {s} (filter {FILTER[s]})", fontsize=10)
    ax.set_xlabel("table size, rows (log scale)")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(fontsize=8)
axes[0].set_ylabel("median time per query (ms)")
fig.suptitle("Median time against table size: the a1 line crosses the id line between "
             "14,400 and 144,000 rows for Scan A (each panel has its own scale)")
fig.tight_layout()
fig.savefig(f"{FIG}/fig_size_lines.png", dpi=150)
plt.close(fig)
print(f"Saved {FIG}/fig_size_lines.png")
