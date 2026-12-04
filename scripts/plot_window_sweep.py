#!/usr/bin/env python3
"""Grouping in use over the query sequence, one line per decision window.

Analogue of paper Figure 12 (sensitivity to the adaptation parameter).
Reads results/window_sweep/W<n>/queries.csv and events.csv.
Writes results/window_sweep/summary.csv and results/figures/fig12_window_sensitivity.png.
"""
import csv
import glob
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "results/window_sweep"
FIG = "results/figures"
os.makedirs(FIG, exist_ok=True)

PHASE = 100                                   # queries per segment in the sweep
GROUP_LEVEL = {"id": 0, "a1": 1, "a20": 2, "a40": 3}
EXPECT = {"A": "a1", "B": "a20", "C": "a40"}  # grouping each segment needs
PHASE_START = {100: "A|B", 200: "B|C"}        # boundaries between phases

def window_of(folder):
    return int(re.search(r"W(\d+)", folder).group(1))

folders = sorted(glob.glob(f"{OUT}/W*/"), key=window_of)
if not folders:
    raise SystemExit(f"no window runs found in {OUT}/")

summary = []
fig, ax = plt.subplots(figsize=(10, 4.5))

for i, folder in enumerate(folders):
    W = window_of(folder)
    queries = list(csv.DictReader(open(f"{folder}queries.csv")))
    seqs = [int(r["seq"]) for r in queries]
    levels = [GROUP_LEVEL[r["segmentby"]] for r in queries]

    # Small vertical offset per window so overlapping step lines stay visible
    offset = (i - (len(folders) - 1) / 2) * 0.06
    ax.step(seqs, [l + offset for l in levels], where="post", lw=1.6,
            label=f"window = {W}")

    switches = []
    events = f"{folder}events.csv"
    if os.path.exists(events):
        for r in csv.DictReader(open(events)):
            s = int(r["seq"])
            lag = (s - 1) % PHASE + 1          # queries of the new phase run before the switch
            cost = float(r["rewrite_seconds"]) + float(r["maintain_seconds"])
            switches.append((s, lag, cost))

    wrong = sum(1 for r in queries if r["segmentby"] != EXPECT[r["segment"]])
    lags = [lag for _, lag, _ in switches]
    summary.append({
        "window": W,
        "switches": len(switches),
        "first_switch_lag": lags[0] if lags else "",
        "mean_switch_lag": round(sum(lags) / len(lags), 1) if lags else "",
        "queries_on_wrong_grouping": wrong,
        "total_queries": len(queries),
        "switching_seconds": round(sum(c for _, _, c in switches), 2),
    })

# Axes: grouping names on the y-axis, phase boundaries on the x-axis
ax.set_yticks([0, 1, 2, 3])
ax.set_yticklabels(["id", "a1", "a20", "a40"])
ax.set_ylabel("grouping in use")
ax.set_xlabel("query sequence number")
for boundary, label in PHASE_START.items():
    ax.axvline(boundary + 0.5, color="black", ls=":", lw=0.8)
for x, label in [(50, "phase A"), (150, "phase B"), (250, "phase C")]:
    ax.text(x, 3.45, label, ha="center", fontsize=9, color="#555555")
ax.set_ylim(-0.5, 3.7)
ax.set_title("Grouping in use across the workload, by decision window "
             "(analogue of paper Figure 12)")
ax.legend(loc="lower right", fontsize=8)
fig.tight_layout()
fig.savefig(f"{FIG}/fig12_window_sensitivity.png", dpi=150)

# Summary table
keys = list(summary[0].keys())
with open(f"{OUT}/summary.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=keys)
    w.writeheader()
    w.writerows(summary)

print(" ".join(f"{k:>24}" for k in keys))
for row in summary:
    print(" ".join(f"{str(row[k]):>24}" for k in keys))
print(f"Saved {FIG}/fig12_window_sensitivity.png and {OUT}/summary.csv")
