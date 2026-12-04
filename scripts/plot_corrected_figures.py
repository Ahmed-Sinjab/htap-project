#!/usr/bin/env python3
"""Regenerate the figures that depend on the corrected results.

Writes:
  results/figures/fig_grouping_by_size.png  grouping result at 144k and 1.44M rows
  results/figures/fig_switch_cost.png       switching cost at both sizes
  results/figures/fig_medium_sweep.png      static vs adaptive total time, 1.44M rows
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
SEGS = ["A", "B", "C"]
FILTER = {"A": "a1", "B": "a20", "C": "a40"}
LENGTHS = [300, 1000, 3000]


def newest(pattern):
    found = sorted(glob.glob(pattern))
    if not found:
        raise SystemExit(f"nothing matches {pattern}")
    return found[-1].rstrip("/") + "/"


SMALL = newest("results/session_*/")
MED = newest("results/medium_session_*/")


def summary(path):
    return {r["segment"]: (float(r["median_ms"]), float(r["stdev_ms"]))
            for r in csv.DictReader(open(path))}


small_id = summary(SMALL + "control_start/summary.csv")
small_a1 = summary(SMALL + "config_a1/summary.csv")
med_id = summary("results/medium_config_id/summary.csv")
med_a1 = summary("results/medium_config_a1/summary.csv")

# ---- Figure 1: grouping result at both sizes ----
fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), sharey=True)
panels = [(axes[0], small_id, small_a1, "144,000 rows"),
          (axes[1], med_id, med_a1, "1.44 million rows")]
x = list(range(len(SEGS)))
for ax, id_data, a1_data, title in panels:
    for offset, data, label, colour in [(-0.2, id_data, "grouped by id", "#7f7f7f"),
                                        (0.2, a1_data, "grouped by a1", "#1f77b4")]:
        ax.bar([xi + offset for xi in x], [data[s][0] for s in SEGS], 0.36,
               yerr=[data[s][1] for s in SEGS], capsize=4, color=colour,
               edgecolor="black", lw=0.5, label=label)
    ax.set_xticks(x)
    ax.set_xticklabels([f"Segment {s}\n(filter {FILTER[s]})" for s in SEGS])
    ax.set_title(title)
axes[0].set_ylabel("median time per query (ms)")
axes[0].legend(fontsize=8)
fig.suptitle("Grouping by the filtered column: faster at 144k rows, slower at 1.44M rows")
fig.tight_layout()
fig.savefig(f"{FIG}/fig_grouping_by_size.png", dpi=150)
plt.close(fig)


# ---- Figure 2: switching cost at both sizes ----
def switch_means(path):
    rows = list(csv.DictReader(open(path)))
    return (statistics.mean(float(r["rewrite_seconds"]) for r in rows),
            statistics.mean(float(r["maintain_seconds"]) for r in rows),
            len(rows))


sm_rw, sm_mt, sm_n = switch_means(SMALL + "adaptive/events.csv")
md_rw, md_mt, md_n = switch_means(MED + "L3000_adaptive/events.csv")

fig, ax = plt.subplots(figsize=(6, 4.2))
labels = [f"144,000 rows\n({sm_n} switches)", f"1.44 million rows\n({md_n} switches)"]
ax.bar(labels, [sm_rw, md_rw], color="#ff7f0e", edgecolor="black", lw=0.5, label="rewrite")
ax.bar(labels, [sm_mt, md_mt], bottom=[sm_rw, md_rw], color="#ffb27a",
       edgecolor="black", lw=0.5, label="maintenance")
for i, (rw, mt) in enumerate([(sm_rw, sm_mt), (md_rw, md_mt)]):
    ax.text(i, rw + mt, f"{rw + mt:.1f} s", ha="center", va="bottom", fontsize=9)
ax.set_ylabel("mean cost per switch (s)")
ax.set_title("Switching cost scales with table size")
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(f"{FIG}/fig_switch_cost.png", dpi=150)
plt.close(fig)


# ---- Figure 3: medium phase-length sweep ----
def totals(folder):
    q = sum(float(r["ms"]) for r in csv.DictReader(open(folder + "queries.csv"))) / 1000
    sw = 0.0
    try:
        for r in csv.DictReader(open(folder + "events.csv")):
            sw += float(r["rewrite_seconds"]) + float(r["maintain_seconds"])
    except FileNotFoundError:
        pass
    return q, sw


static_tot, adaptive_tot = [], []
for L in LENGTHS:
    sq, ssw = totals(f"{MED}L{L}_static/")
    aq, asw = totals(f"{MED}L{L}_adaptive/")
    static_tot.append(sq + ssw)
    adaptive_tot.append(aq + asw)
    print(f"L={L}: static {sq + ssw:.1f} s, adaptive {aq + asw:.1f} s (switching {asw:.1f} s)")

fig, ax = plt.subplots(figsize=(6.5, 4.2))
ax.plot(LENGTHS, static_tot, "o-", label="static (id fixed)")
ax.plot(LENGTHS, adaptive_tot, "s-", label="adaptive")
for L, s, a in zip(LENGTHS, static_tot, adaptive_tot):
    ax.annotate(f"{s:.0f} s", (L, s), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8)
    ax.annotate(f"{a:.0f} s", (L, a), textcoords="offset points", xytext=(0, -14), ha="center", fontsize=8)
ax.set_xscale("log")
ax.set_xticks(LENGTHS)
ax.set_xticklabels([str(L) for L in LENGTHS])
ax.set_xlabel("queries per segment (log scale)")
ax.set_ylabel("total time (s)")
ax.set_title("1.44M rows: adaptive does not overtake static in the tested range")
ax.legend(fontsize=8)
ax.grid(True, which="both", alpha=0.3)
fig.tight_layout()
fig.savefig(f"{FIG}/fig_medium_sweep.png", dpi=150)
plt.close(fig)

print(f"Saved {FIG}/fig_grouping_by_size.png, fig_switch_cost.png, fig_medium_sweep.png")
