#!/usr/bin/env python3
"""Per-query timeline of the adaptive run, an analogue of paper Figure 9.

Usage: python3 scripts/plot_timeline.py [session_folder]
Default: the newest results/session_*/ folder.
Reads <session>/adaptive/queries.csv, <session>/adaptive/events.csv and
<session>/static/queries.csv. Writes results/figures/fig9_timeline.png.
"""
import csv
import glob
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

if len(sys.argv) > 1:
    S = sys.argv[1]
else:
    sessions = sorted(glob.glob("results/session_*/"))
    if not sessions:
        raise SystemExit("no results/session_*/ folder found")
    S = sessions[-1]
S = S.rstrip("/") + "/"

OUT = "results/figures"
os.makedirs(OUT, exist_ok=True)

# Colour for each grouping, and each segment's marker
GROUP_COLOUR = {"id": "#bbbbbb", "a1": "#cfe8ff", "a20": "#ffe1b8", "a40": "#d4f5d0"}
SEG_MARKER = {"A": "o", "B": "s", "C": "^"}
SEG_COLOUR = {"A": "#1f77b4", "B": "#ff7f0e", "C": "#2ca02c"}


def load_queries(path):
    rows = []
    with open(path) as f:
        for r in csv.DictReader(f):
            rows.append({"seq": int(r["seq"]), "ms": float(r["ms"]),
                         "segment": r["segment"], "grouping": r["segmentby"]})
    return rows


adaptive = load_queries(f"{S}adaptive/queries.csv")
static = load_queries(f"{S}static/queries.csv")

switches = []
ev_path = f"{S}adaptive/events.csv"
if os.path.exists(ev_path):
    with open(ev_path) as f:
        for r in csv.DictReader(f):
            switches.append((int(r["seq"]), r["from"], r["to"]))

fig, ax = plt.subplots(figsize=(11, 4.8))

# 1. Shade the background by the grouping in place, one band per run of equal grouping
start = adaptive[0]["seq"]
for i in range(1, len(adaptive) + 1):
    if i == len(adaptive) or adaptive[i]["grouping"] != adaptive[i - 1]["grouping"]:
        end = adaptive[i - 1]["seq"]
        g = adaptive[i - 1]["grouping"]
        ax.axvspan(start - 0.5, end + 0.5, color=GROUP_COLOUR.get(g, "#eeeeee"),
                   alpha=0.6, lw=0)
        ax.text((start + end) / 2, 0, f"grouped by {g}", ha="center", va="bottom",
                fontsize=8, color="#555555")
        if i < len(adaptive):
            start = adaptive[i]["seq"]

# 2. Static grouping (id fixed) as a grey line, for reference
ax.plot([q["seq"] for q in static], [q["ms"] for q in static],
        color="#888888", lw=1, ls="--", label="static (id fixed)")

# 3. Adaptive per-query times, coloured and shaped by segment
for seg in ["A", "B", "C"]:
    pts = [q for q in adaptive if q["segment"] == seg]
    ax.scatter([q["seq"] for q in pts], [q["ms"] for q in pts],
               marker=SEG_MARKER[seg], color=SEG_COLOUR[seg], s=22,
               label=f"adaptive, segment {seg}", zorder=3)

# 4. Mark each switch
for seq, frm, to in switches:
    ax.axvline(seq - 0.5, color="black", lw=0.8, ls=":", zorder=2)
    ax.text(seq - 0.5, ax.get_ylim()[1] * 0.97, f" {frm}->{to}", fontsize=7,
            rotation=90, va="top", ha="left")

ax.set_xlabel("query sequence number")
ax.set_ylabel("time per query (ms)")
ax.set_title("Per-query time across the workload: adaptive grouping follows each phase")
ax.set_xlim(adaptive[0]["seq"] - 1, adaptive[-1]["seq"] + 1)
ax.set_ylim(0, max(q["ms"] for q in static) * 1.1)
ax.legend(loc="upper right", fontsize=8, ncol=2)
fig.tight_layout()

out_path = f"{OUT}/fig9_timeline.png"
fig.savefig(out_path, dpi=150)
print(f"Session: {S}")
print(f"Saved {out_path}")
