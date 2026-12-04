#!/usr/bin/env python3
"""Static vs adaptive total time by phase length at 14,400 rows, in the style of
fig_small_sweep.png. Reads results/sweep_tiny/ and writes results/figures/fig_tiny_sweep.png.
"""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SWEEP = "results/sweep_tiny"
FIG = "results/figures"
os.makedirs(FIG, exist_ok=True)
LENGTHS = [30, 100, 300, 1000]


def totals(folder):
    q = sum(float(r["ms"]) for r in csv.DictReader(open(f"{folder}queries.csv"))) / 1000
    sw = 0.0
    try:
        for r in csv.DictReader(open(f"{folder}events.csv")):
            sw += float(r["rewrite_seconds"]) + float(r["maintain_seconds"])
    except FileNotFoundError:
        pass
    return q, sw


static_tot, adaptive_tot = [], []
for L in LENGTHS:
    sq, ssw = totals(f"{SWEEP}/L{L}_static/")
    aq, asw = totals(f"{SWEEP}/L{L}_adaptive/")
    static_tot.append(sq + ssw)
    adaptive_tot.append(aq + asw)
    print(f"L={L}: static {sq + ssw:.2f} s, adaptive {aq + asw:.2f} s (switching {asw:.2f} s)")

fig, ax = plt.subplots(figsize=(6.5, 4.2))
ax.plot(LENGTHS, static_tot, "o-", label="static (id fixed)")
ax.plot(LENGTHS, adaptive_tot, "s-", label="adaptive")
for L, s, a in zip(LENGTHS, static_tot, adaptive_tot):
    ax.annotate(f"{s:.2f} s", (L, s), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8)
    ax.annotate(f"{a:.2f} s", (L, a), textcoords="offset points", xytext=(0, -14), ha="center", fontsize=8)
ax.set_xscale("log")
ax.set_xticks(LENGTHS)
ax.set_xticklabels([str(L) for L in LENGTHS])
ax.set_xlabel("queries per segment (log scale)")
ax.set_ylabel("total time (s)")
ax.set_title("14,400 rows: static and adaptive total time by phase length")
ax.legend(fontsize=8)
ax.grid(True, which="both", alpha=0.3)
fig.tight_layout()
fig.savefig(f"{FIG}/fig_tiny_sweep.png", dpi=150)
plt.close(fig)
print(f"Saved {FIG}/fig_tiny_sweep.png")
