#!/usr/bin/env python3
"""Switching cost at three table sizes, stacked into rewrite and maintenance.

Writes results/figures/fig_switch_cost.png (replaces the two-size version).
14,400 rows: all 36 switches from the sweep_tiny adaptive runs.
144,000 rows: the final small session's adaptive run.
1.44 million rows: the medium session's L3000 adaptive run.
"""
import csv
import glob
import os
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FIG = "results/figures"
os.makedirs(FIG, exist_ok=True)


def switch_means(paths):
    rw, mt = [], []
    for p in paths:
        for r in csv.DictReader(open(p)):
            rw.append(float(r["rewrite_seconds"]))
            mt.append(float(r["maintain_seconds"]))
    return statistics.mean(rw), statistics.mean(mt), len(rw)


tiny = switch_means(glob.glob("results/sweep_tiny/L*_adaptive/events.csv"))
session = sorted(glob.glob("results/session_*/"))[-1]
small = switch_means([session + "adaptive/events.csv"])
medium_session = sorted(glob.glob("results/medium_session_*/"))[-1]
medium = switch_means([medium_session + "L3000_adaptive/events.csv"])

sizes = [("14,400 rows\n(1 chunk)", tiny),
         ("144,000 rows\n(10 chunks)", small),
         ("1.44 million rows\n(100 chunks)", medium)]

fig, ax = plt.subplots(figsize=(7.5, 4.6))
labels = [s[0] for s in sizes]
rw = [s[1][0] for s in sizes]
mt = [s[1][1] for s in sizes]
ax.bar(labels, rw, color="#ff7f0e", edgecolor="black", lw=0.5, label="rewrite")
ax.bar(labels, mt, bottom=rw, color="#ffb27a", edgecolor="black", lw=0.5, label="maintenance")
for i, (r, m) in enumerate(zip(rw, mt)):
    ax.text(i, r + m, f"{r + m:.2f} s" if r + m < 1 else f"{r + m:.1f} s",
            ha="center", va="bottom", fontsize=9)
ax.set_ylabel("mean cost per switch (s)")
ax.set_title("Switching cost follows the number of chunks")
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(f"{FIG}/fig_switch_cost.png", dpi=150)
plt.close(fig)

for (name, (r, m, n)) in sizes:
    print(f"{name.replace(chr(10), ' ')}: {n} switches, rewrite {r:.3f} s, maintenance {m:.3f} s")
print(f"Saved {FIG}/fig_switch_cost.png")
