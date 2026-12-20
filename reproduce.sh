#!/bin/bash
# Reproduce the project.
#   ./reproduce.sh analyze   -> re-derive every number and chart from the committed logs (exact, deterministic)
#   ./reproduce.sh rerun3b   -> rerun study 3b (the emergent-bureaucracy study) with fresh model calls, then analyze
#   ./reproduce.sh rerun     -> rerun studies 1, 2, 3a and 3b with fresh model calls, then analyze
# Requirements: Python 3.11+, matplotlib, and the `claude` CLI logged in (Claude Code 2.1.351 used here).
# Note: rules_s3b_classified.json is a human-style rating of the rules from the committed logs. After a rerun the
# rules differ, so that file must be redone (see post3b.py) before the rule-class numbers mean anything.
set -euo pipefail
cd "$(dirname "$0")"
mode="${1:-analyze}"
if [ "$mode" = "rerun" ]; then
  for p in lean reviewed bureaucratic; do for r in 1 2 3 4 5; do python3 team.py "$p" "$r" haiku > /dev/null 2>&1 & done; done; wait
  for p in lean reviewed signoff nudge bureaucratic; do for r in 1 2 3 4 5; do TRANSCRIPT=shared python3 team.py "$p" "$r" haiku > /dev/null 2>&1 & done; done; wait
  for c in static editable incidents_static incidents; do for r in 1 2 3 4 5; do python3 team3.py "$c" "$r" haiku > /dev/null 2>&1 & done; done; wait
fi
if [ "$mode" = "rerun" ] || [ "$mode" = "rerun3b" ]; then
  for c in static editable incidents_static incidents; do for r in 1 2 3 4 5; do python3 team3b.py "$c" "$r" haiku > /dev/null 2>&1 & done; done; wait
fi
python3 analyze.py > /dev/null
python3 analyze2.py > /dev/null
python3 combine.py > /dev/null
python3 charts.py > /dev/null
python3 analyze3.py > /dev/null
python3 analyze3.py --3b > /dev/null
python3 post3b.py > /dev/null
python3 charts3.py > /dev/null
python3 charts_tds.py > /dev/null
python3 ledger_monitor.py > /dev/null
echo "done: results*.csv, tasks_s3*.csv, numbers*.json, figures/"
