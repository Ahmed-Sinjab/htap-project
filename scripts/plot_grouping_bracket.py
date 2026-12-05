#!/usr/bin/env python3
"""Figure 2: grouping by id and a1 at 144,000 and 1.44 million rows (with closing id control).
Run from the project folder. Writes report/figures/fig_grouping_by_size_bracket.png."""
import csv, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

S = "results/session_20261201_1811/"
M = "results/medium_bracket_20261205/"

def load(folder):
    rows = {r["segment"]: r for r in csv.DictReader(open(folder + "/summary.csv"))}
    return ([float(rows[s]["median_ms"]) for s in "ABC"], [float(rows[s]["stdev_ms"]) for s in "ABC"])

panels = [("144,000 rows", [("id", S + "control_start", "grey"), ("a1", S + "config_a1", "tab:blue")]),
          ("1.44 million rows", [("id, before", M + "id_start", "grey"), ("a1", M + "a1", "tab:blue"),
                                 ("id, after", M + "id_end", "lightgrey")])]
fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), sharey=True)
for ax, (title, series) in zip(axes, panels):
    w = 0.8 / len(series)
    for i, (label, folder, colour) in enumerate(series):
        med, sd = load(folder)
        ax.bar([x + (i - (len(series) - 1) / 2) * w for x in range(3)], med, w, yerr=sd, capsize=3,
               color=colour, edgecolor="black", lw=0.5, label=label)
    ax.set_xticks(range(3), ["Scan A", "Scan B", "Scan C"])
    ax.set_title(title)
    ax.legend(fontsize=9)
    ax.set_ylim(0, 85)
axes[0].set_ylabel("median time per query (ms)")
fig.tight_layout()
os.makedirs("report/figures", exist_ok=True)
fig.savefig("report/figures/fig_grouping_by_size_bracket.png", dpi=150)
