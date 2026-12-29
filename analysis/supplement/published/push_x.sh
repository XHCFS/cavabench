#!/bin/bash
# reading X on the 40 published test recordings, by the rule in x-rule.md
# a kernel that finds no free session waits, it is pushed again only after Kaggle said so
# this job writes the script and does not run it
cd /home/lab/final-work/x || exit 1
(set -o noclobber; : > push_x.lock) 2> /dev/null || { echo "started before"; exit 1; }
exec >> push_x.log 2>&1
export KAGGLE_CONFIG_DIR=/home/lab/.kaggle4 PIPE=/home/lab/final-work/x/plx RUNGS=20 SEEDS="11 12"; unset CM_PY
kag() { timeout 300 /home/lab/venv/bin/python -B /home/lab/work/tools/kag.py "$@"; }
for i in 0 1 2 3 4; do
  while [ $SECONDS -lt 28800 ]; do
    kag push lab96-x20t$i lab96-t1,lab96-t2,lab96-t3,lab96-t4 /home/lab/tmp/e103/look/t$i.txt 2 > push_x$i.log 2>&1 && { echo "$(date +%T) t$i pushed"; break; }
    grep -q "session count" push_x$i.log || { echo "$(date +%T) t$i $(tail -1 push_x$i.log | cut -c1-200)"; break; }
    sleep 45
  done
done
echo PUSHED
