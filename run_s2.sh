#!/bin/bash
cd /home/claude/busywork
export TRANSCRIPT=shared
for p in lean reviewed signoff nudge bureaucratic; do for r in 1 2 3 4 5; do
  python3 team.py $p $r haiku > /dev/null 2>&1 &
done; done
wait
echo S2_DONE
