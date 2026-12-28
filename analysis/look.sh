#!/bin/bash
# the one run of the paper from end to end on one machine: 40 test recordings, 20 and then 40 times, noise seeds 21 and 22
# the lab ran the same steps on Kaggle, five machines with two recordings side by side on each
# usage: look.sh DATA ROOT   PY and CM_PY are the two python commands
[ $# -eq 2 ] || { sed -n '2,/^# usage/p' "$0"; exit 1; }
[ -n "$CM_PY" ] || { echo "the rule needs CaImAn, set CM_PY"; exit 1; }
set -e -o pipefail
here=$(dirname "$(realpath "$0")")
. "$here/python.sh"
export RUNGS="20 40" SEEDS="21 22"
"$here/run.sh" "$1" test "$2"
"$PY" "$here/../benchmark/settings.py" test | cut -d' ' -f1 | sed 's|.*/||' > "$2/names.txt"
"$PY" "$here/look.py" "$2" "$2/names.txt" N20 N40 | tee "$2/verdict.txt"
"$PY" "$here/compare.py" "$2" "$here/../results/look" 20 40
