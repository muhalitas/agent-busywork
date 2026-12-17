#!/bin/bash
# Reproduce both studies.
#   ./reproduce.sh analyze   -> re-derive every number and chart from the committed logs (exact, deterministic)
#   ./reproduce.sh rerun     -> run all 40 team runs again with fresh model calls, then analyze
# Requirements: Python 3.11+, matplotlib, and the `claude` CLI logged in (Claude Code 2.1.351 used here).
set -euo pipefail
cd "$(dirname "$0")"
if [ "${1:-analyze}" = "rerun" ]; then
  mkdir -p runs
  for p in lean reviewed bureaucratic; do for r in 1 2 3 4 5; do
    python3 team.py "$p" "$r" haiku > /dev/null 2>&1 &
  done; done
  wait
  for p in lean reviewed signoff nudge bureaucratic; do for r in 1 2 3 4 5; do
    TRANSCRIPT=shared python3 team.py "$p" "$r" haiku > /dev/null 2>&1 &
  done; done
  wait
fi
python3 analyze.py
python3 analyze2.py > /dev/null
python3 combine.py
python3 charts.py
