#!/usr/bin/env python3
"""Read pooled scan timings and write summary stats and a histogram per segment.

Usage: python3 scripts/plot_histogram.py <pooled.csv> <output_dir>
"""
import csv
import statistics
import sys
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")  # no display needed
import matplotlib.pyplot as plt

pooled, outdir = sys.argv[1], sys.argv[2]

times = defaultdict(list)
with open(pooled) as f:
    for row in csv.DictReader(f):
        times[row["segment"]].append(float(row["ms"]))

# Summary table
lines = ["segment,n,min_ms,median_ms,mean_ms,stdev_ms,max_ms"]
for seg in sorted(times):
    v = sorted(times[seg])
    lines.append(
        f"{seg},{len(v)},{v[0]:.2f},{statistics.median(v):.2f},"
        f"{statistics.mean(v):.2f},{statistics.stdev(v):.2f},{v[-1]:.2f}"
    )
with open(f"{outdir}/summary.csv", "w") as f:
    f.write("\n".join(lines) + "\n")
print("\n".join(lines))

# One histogram per segment, sharing the x-axis scale so they're comparable
segs = sorted(times)
fig, axes = plt.subplots(1, len(segs), figsize=(5 * len(segs), 4), sharex=True)
if len(segs) == 1:
    axes = [axes]
all_vals = [x for v in times.values() for x in v]
for ax, seg in zip(axes, segs):
    ax.hist(times[seg], bins=12, range=(min(all_vals), max(all_vals)),
            edgecolor="black")
    ax.axvline(statistics.median(times[seg]), color="red", linestyle="--",
               label="median")
    ax.set_title(f"Segment {seg}")
    ax.set_xlabel("time (ms)")
    ax.set_ylabel("count")
    ax.legend()
fig.suptitle("Scan time distribution (pooled across repeats)")
fig.tight_layout()
fig.savefig(f"{outdir}/histogram.png", dpi=150)
print(f"Saved {outdir}/histogram.png")
