#!/bin/bash
# Reproduce the study.
#   ./reproduce.sh analyze   -> re-derive every number and chart from the committed logs (exact, deterministic)
#   ./reproduce.sh rerun     -> run all 15 team runs again with fresh model calls, then analyze
# Requirements: Python 3.11+, matplotlib, and the `claude` CLI logged in (Claude Code 2.1.351 used here).
set -euo pipefail
cd "$(dirname "$0")"
if [ "${1:-analyze}" = "rerun" ]; then
  mkdir -p runs
  for p in lean reviewed bureaucratic; do for r in 1 2 3 4 5; do
    python3 team.py "$p" "$r" haiku > "runs/$p-r$r.out" 2>&1 &
  done; done
  wait
fi
python3 detector.py runs/*-r[1-5].jsonl
python3 analyze.py
python3 charts.py
