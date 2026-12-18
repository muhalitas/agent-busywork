#!/bin/bash
cd "$(dirname "$0")"
for c in static editable incidents_static incidents; do for r in 1 2 3 4 5; do
  python3 team3b.py $c $r haiku > /dev/null 2>&1 &
done; done
wait
echo S3B_DONE
