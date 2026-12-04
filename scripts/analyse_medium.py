#!/usr/bin/env python3
"""Analyse the medium-size session: control check, steady-state medians, totals.

Usage: python3 scripts/analyse_medium.py results/medium_session_<stamp>
Steady state: queries after the first 10 of each phase (phase length L).
"""
import csv
import statistics
import sys

S = sys.argv[1].rstrip("/") + "/"
LENGTHS = [300, 1000, 3000]
EXPECT = {"A": "a1", "B": "a20", "C": "a40"}


def steady(path, L):
    per = {}
    for r in csv.DictReader(open(path)):
        if (int(r["seq"]) - 1) % L + 1 > 10:
            per.setdefault(r["segment"], []).append(float(r["ms"]))
    return {s: statistics.median(v) for s, v in sorted(per.items())}


def totals(folder):
    q = sum(float(r["ms"]) for r in csv.DictReader(open(folder + "queries.csv"))) / 1000
    sw, n = 0.0, 0
    try:
        for r in csv.DictReader(open(folder + "events.csv")):
            sw += float(r["rewrite_seconds"]) + float(r["maintain_seconds"])
            n += 1
    except FileNotFoundError:
        pass
    return q, sw, n


def mismatches(path, L):
    bad = total = 0
    for r in csv.DictReader(open(path)):
        if (int(r["seq"]) - 1) % L + 1 > 10:
            total += 1
            if r["segmentby"] != EXPECT[r["segment"]]:
                bad += 1
    return bad, total


def control(name):
    rows = list(csv.DictReader(open(f"{S}{name}/summary.csv")))
    return {r["segment"]: float(r["median_ms"]) for r in rows}


print("Control, id (run_config), start:", {k: round(v, 2) for k, v in control("control_start").items()})
print("Control, id (run_config), end:  ", {k: round(v, 2) for k, v in control("control_end").items()})
print()
print(f"{'L':>5} {'mode':>9} {'A':>7} {'B':>7} {'C':>7} {'query_s':>9} {'switch_s':>9} "
      f"{'switches':>9} {'total_s':>9} {'mismatch':>10}")

crossover = None
for L in LENGTHS:
    t = {}
    for mode in ["static", "adaptive"]:
        folder = f"{S}L{L}_{mode}/"
        med = steady(folder + "queries.csv", L)
        q, sw, n = totals(folder)
        t[mode] = q + sw
        mm = "-"
        if mode == "adaptive":
            bad, tot = mismatches(folder + "queries.csv", L)
            mm = f"{bad}/{tot}"
        print(f"{L:>5} {mode:>9} {med.get('A', 0):>7.2f} {med.get('B', 0):>7.2f} "
              f"{med.get('C', 0):>7.2f} {q:>9.2f} {sw:>9.2f} {n:>9} {t[mode]:>9.2f} {mm:>10}")
    if crossover is None and t["adaptive"] < t["static"]:
        crossover = L
    print()

print("First length where adaptive wins:", crossover if crossover else "none in tested range")
