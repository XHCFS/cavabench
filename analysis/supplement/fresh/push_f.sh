#!/bin/bash
# the prospective reading on the fresh recordings, by the rule in JOURNAL.md, cycle 113, 03:13, and cycle 114
# a kernel that finds no free session waits, it is pushed again only after Kaggle said so
cd /home/lab/tmp/e114 || exit 1
(set -o noclobber; : > push_f.lock) 2> /dev/null || { echo "started before"; exit 1; }
exec >> push_f.log 2>&1
export KAGGLE_CONFIG_DIR=/home/lab/.kaggle4 PIPE=/home/lab/tmp/e111/pl RUNGS=20 SEEDS="31 32"; unset CM_PY
sha256sum --quiet -c lists.sha256 || { echo "a list changed"; exit 1; }
kag() { timeout 300 /home/lab/venv/bin/python -B /home/lab/work/tools/kag.py "$@"; }
until kag status lab96-e114cut | grep -q COMPLETE; do sleep 15; [ $SECONDS -lt 3000 ] || { echo "no cut"; exit 1; }; done
K=lab96-b2test0,lab96-b2test1,lab96-b2test2,lab96-b2test3,lab96-b2test4,lab96-b2test5,lab96-b2test6,lab96-b2mend0,lab96-e114cut
for i in 0 1 2 3 4; do
  while [ $SECONDS -lt 28800 ]; do
    (cd /home/lab/tmp/e111 && sha256sum --quiet -c pl.sha256) || { echo "changed since the freeze"; exit 1; }
    kag push lab96-e114f$i lab96-t1 f$i.txt 2 $K > push_f$i.log 2>&1 && { echo "$(date +%T) f$i pushed"; break; }
    grep -q "session count" push_f$i.log || { echo "$(date +%T) f$i $(tail -1 push_f$i.log | cut -c1-200)"; break; }
    sleep 45
  done
done
echo PUSHED
