#!/bin/bash
# the run on the 40 test recordings from end to end on one machine, noise seeds 21 and 22
# NOISE=corrected   20 and 10 times, also when nothing is said
#   RUNGS="20 10 2 3 20.0 20.00" adds the codecs of today, one.py has the list, they need an ffmpeg with libx265
# NOISE=first       the first look of the paper, 20 and then 40 times
# the lab ran the same steps on Kaggle, five machines with two recordings side by side on each
# usage: look.sh DATA ROOT   PY and CM_PY are the two python commands
[ $# -eq 2 ] || { sed -n '2,/^# usage/p' "$0"; exit 1; }
[ -n "$CM_PY" ] || { echo "the rule needs CaImAn, set CM_PY"; exit 1; }
set -e -o pipefail
here=$(dirname "$(realpath "$0")")
. "$here/python.sh"
export NOISE=${NOISE:-corrected} SEEDS="21 22"
[ "$NOISE" = first ] && RUNGS="20 40" || RUNGS=${RUNGS:-20 10}
export RUNGS
"$here/run.sh" "$1" test "$2"
if [ "$NOISE" = first ]; then ref=historical/look; else ref=look_corrected; fi
tail -n +2 "$here/../results/$ref/r_N20.tsv" | cut -f1 > "$2/names.txt"
if [ "$NOISE" = first ]; then
  "$PY" "$here/look.py" "$2" "$2/names.txt" N20 N40 | tee "$2/verdict.txt"
  "$PY" "$here/compare.py" "$2" "$here/../results/historical/look" 20 40
else
  "$here/read.sh" "$2" "$2/names.txt" $RUNGS | tee "$2/verdict.txt"
  "$PY" "$here/compare.py" "$2" "$here/../results/look_corrected" 20 10
fi
