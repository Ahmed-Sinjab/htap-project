#!/usr/bin/env python3
"""Smallest phase length (30 queries per segment) at 144,000 rows.

Stacked bars: query time and switching time for static and adaptive.
Writes results/figures/fig_smallest_phase.png.
"""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SWEEP = "results/sweep"
FIG = "results/figures"
os.makedirs(FIG, exist_ok=True)


def split(folder):
    q = sum(float(r["ms"]) for r in csv.DictReader(open(f"{folder}queries.csv"))) / 1000
    sw = 0.0
    try:
        for r in csv.DictReader(open(f"{folder}events.csv")):
            sw += float(r["rewrite_seconds"]) + float(r["maintain_seconds"])
    except FileNotFoundError:
        pass
    return q, sw


sq, ssw = split(f"{SWEEP}/L30_static/")
aq, asw = split(f"{SWEEP}/L30_adaptive/")
print(f"static: query {sq:.2f} s, switching {ssw:.2f} s, total {sq + ssw:.2f} s")
print(f"adaptive: query {aq:.2f} s, switching {asw:.2f} s, total {aq + asw:.2f} s")

labels = ["static (id fixed)", "adaptive"]
q_vals = [sq, aq]
s_vals = [ssw, asw]

fig, ax = plt.subplots(figsize=(6, 4.2))
ax.bar(labels, q_vals, color="#1f77b4", edgecolor="black", lw=0.5, label="query time")
ax.bar(labels, s_vals, bottom=q_vals, color="#ff7f0e", edgecolor="black", lw=0.5,
       label="switching time")
for i, (q, s) in enumerate(zip(q_vals, s_vals)):
    ax.text(i, q + s, f"{q + s:.1f} s", ha="center", va="bottom", fontsize=9)
ax.set_ylabel("total time (s)")
ax.set_title("30 queries per segment, 144,000 rows: switching dominates")
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(f"{FIG}/fig_smallest_phase.png", dpi=150)
plt.close(fig)
print(f"Saved {FIG}/fig_smallest_phase.png")
