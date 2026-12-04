#!/usr/bin/env python3
"""Two figures for the report.

Figure A (fig_size_comparison.png): steady-state per-query medians at 144k and 1.44M
rows, for static and adaptive, plus the mean cost per switch at each size.

Figure B (fig_grouping_bars.png): per-segment medians with spread for the three
configurations in the final session (id control, a1 grouping, id control again).

Usage: python3 scripts/plot_report_figures.py [session_folder]
Default session: the newest results/session_*/ folder.
"""
import csv
import glob
import os
import statistics
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "results/figures"
os.makedirs(OUT, exist_ok=True)

if len(sys.argv) > 1:
    S = sys.argv[1].rstrip("/") + "/"
else:
    sessions = sorted(glob.glob("results/session_*/"))
    if not sessions:
        raise SystemExit("no results/session_*/ folder found")
    S = sessions[-1]

SMALL = {"static": f"{S}static/", "adaptive": f"{S}adaptive/"}
MEDIUM = {"static": "results/medium_static/", "adaptive": "results/medium_adaptive/"}
SEGS = ["A", "B", "C"]
FILTERS = {"A": "a1", "B": "a20", "C": "a40"}


def steady(folder):
    """Median per segment over the steady state: queries after the first 10 of each phase."""
    per = {}
    for r in csv.DictReader(open(folder + "queries.csv")):
        if (int(r["seq"]) - 1) % 30 + 1 > 10:
            per.setdefault(r["segment"], []).append(float(r["ms"]))
    return {s: statistics.median(v) for s, v in per.items()}


def switch_cost(folder):
    """Mean seconds per switch (rewrite plus maintenance)."""
    vals = [float(r["rewrite_seconds"]) + float(r["maintain_seconds"])
            for r in csv.DictReader(open(folder + "events.csv"))]
    return statistics.mean(vals) if vals else 0.0


# ---------- Figure A: table size ----------
small = {k: steady(v) for k, v in SMALL.items()}
medium = {k: steady(v) for k, v in MEDIUM.items()}
sw_small = switch_cost(SMALL["adaptive"])
sw_medium = switch_cost(MEDIUM["adaptive"])

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.2),
                               gridspec_kw={"width_ratios": [2, 1]})
labels = ["144k static", "144k adaptive", "1.44M static", "1.44M adaptive"]
colours = ["#9e9e9e", "#ff7f0e", "#c7c7c7", "#ffb27a"]
values = [[small["static"][s], small["adaptive"][s],
           medium["static"][s], medium["adaptive"][s]] for s in SEGS]
x = list(range(len(SEGS)))
width = 0.2
for i, (lab, col) in enumerate(zip(labels, colours)):
    ax1.bar([xi + (i - 1.5) * width for xi in x], [v[i] for v in values],
            width, label=lab, color=col, edgecolor="black", lw=0.5)
ax1.set_xticks(x)
ax1.set_xticklabels([f"Segment {s}" for s in SEGS])
ax1.set_ylabel("median time per query (ms)")
ax1.set_title("Steady-state per-query time")
ax1.legend(fontsize=8)

ax2.bar(["144k rows", "1.44M rows"], [sw_small, sw_medium],
        color=["#ff7f0e", "#ffb27a"], edgecolor="black", lw=0.5)
for i, v in enumerate([sw_small, sw_medium]):
    ax2.text(i, v, f"{v:.1f} s", ha="center", va="bottom", fontsize=9)
ax2.set_ylabel("mean cost per switch (s)")
ax2.set_title("Switching cost")
fig.suptitle("Table size changes the switching cost and the per-query gain (1.44M: provisional)")
fig.tight_layout()
fig.savefig(f"{OUT}/fig_size_comparison.png", dpi=150)
plt.close(fig)

# ---------- Figure B: grouping bars (one session) ----------
conditions = [("control_start", "id (control, start)"),
              ("config_a1", "a1 grouping"),
              ("control_end", "id (control, end)")]
data = {}
for folder, name in conditions:
    rows = list(csv.DictReader(open(f"{S}{folder}/summary.csv")))
    data[name] = {r["segment"]: (float(r["median_ms"]), float(r["stdev_ms"])) for r in rows}

fig, ax = plt.subplots(figsize=(8, 4.2))
colours = ["#7f7f7f", "#1f77b4", "#7f7f7f"]
width = 0.26
for i, (_, name) in enumerate(conditions):
    med = [data[name][s][0] for s in SEGS]
    err = [data[name][s][1] for s in SEGS]
    ax.bar([xi + (i - 1) * width for xi in x], med, width, yerr=err, capsize=4,
           label=name, color=colours[i], edgecolor="black", lw=0.5)
ax.set_xticks(x)
ax.set_xticklabels([f"Segment {s}\n(filter {FILTERS[s]})" for s in SEGS])
ax.set_ylabel("median time per query (ms)")
ax.set_title("Grouping by a1 speeds up Scan A; the controls bracket the session")
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(f"{OUT}/fig_grouping_bars.png", dpi=150)
plt.close(fig)

print(f"Session used: {S}")
print(f"Saved {OUT}/fig_size_comparison.png")
print(f"Saved {OUT}/fig_grouping_bars.png")
