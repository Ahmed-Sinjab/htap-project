#!/usr/bin/env python3
"""Grouping result at three table sizes, in the same style as fig_grouping_by_size.png.

One panel per size, each with its own y-axis scale. Bars are medians; error bars are
standard deviations of the timed passes. Writes results/figures/fig_grouping_three_sizes.png.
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


def summary(path):
    return {r["segment"]: (float(r["median_ms"]), float(r["stdev_ms"]))
            for r in csv.DictReader(open(path))}


session = sorted(glob.glob("results/session_*/"))[-1]
panels = [
    ("14,400 rows (1 chunk)",
     summary("results/tiny_config_id/summary.csv"), summary("results/tiny_config_a1/summary.csv")),
    ("144,000 rows (10 chunks)",
     summary(session + "control_start/summary.csv"), summary(session + "config_a1/summary.csv")),
    ("1.44 million rows (100 chunks)",
     summary("results/medium_config_id/summary.csv"), summary("results/medium_config_a1/summary.csv")),
]

fig, axes = plt.subplots(1, 3, figsize=(13, 4.6))
x = list(range(len(SEGS)))
for ax, (title, id_data, a1_data) in zip(axes, panels):
    for offset, data, label, colour in [(-0.2, id_data, "grouped by id", "#7f7f7f"),
                                        (0.2, a1_data, "grouped by a1", "#1f77b4")]:
        ax.bar([xi + offset for xi in x], [data[s][0] for s in SEGS], 0.36,
               yerr=[data[s][1] for s in SEGS], capsize=4, color=colour,
               edgecolor="black", lw=0.5, label=label)
        for xi, s in zip(x, SEGS):
            ax.text(xi + offset, data[s][0] + data[s][1], f"{data[s][0]:.1f}",
                    ha="center", va="bottom", fontsize=7)
    ax.set_xticks(x)
    ax.set_xticklabels([f"Segment {s}\n(filter {FILTER[s]})" for s in SEGS], fontsize=8)
    ax.set_title(title, fontsize=10)
    ax.grid(axis="y", alpha=0.3)
axes[0].set_ylabel("median time per query (ms)")
axes[0].legend(fontsize=8)
fig.suptitle("Grouping by the filtered column at three table sizes "
             "(each panel has its own scale)")
fig.tight_layout()
fig.savefig(f"{FIG}/fig_grouping_three_sizes.png", dpi=150)
plt.close(fig)
print(f"Saved {FIG}/fig_grouping_three_sizes.png")
