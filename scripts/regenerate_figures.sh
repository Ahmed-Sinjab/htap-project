#!/usr/bin/env bash
# Regenerate every report figure from the trusted results.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 scripts/plot_timeline.py
python3 scripts/plot_window_sweep.py
python3 scripts/analyse_sweep.py
python3 scripts/plot_small_sweep.py
MED_SESSION=${MED_SESSION:-results/medium_session_20261203_2057/} python3 scripts/plot_corrected_figures.py
rm -f results/figures/fig_size_comparison.png
ls -l results/figures
