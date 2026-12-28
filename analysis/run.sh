#!/bin/bash
# test_batch.sh on every recording of a half, one after the other, with the settings of benchmark/recordings.tsv
# a recording whose log has all that is asked for is not run again, so a stopped run goes on where it was
# one on which Suite2p or CaImAn crashed on the original or on a second recording runs once more, by point 8 of the rule
# ROOT/rerun.txt names those and ROOT/first keeps their first run
# RUNGS, SEEDS, PY, CM_PY and JOBS as pipe.sh takes them, SCRIPTS another folder with its scripts
# usage: run.sh DATA HALF ROOT [PATTERN]
[ $# -ge 3 ] || { sed -n '2,/^# usage/p' "$0"; exit 1; }
here=$(dirname "$(realpath "$0")") bad=
. "$here/python.sh"
# recordings.tsv has the frame rate of the recordings as they are
unset EVERY
DATA=$(realpath "$1") HALF=$2
mkdir -p "$3" && ROOT=$(realpath "$3") || exit 1
list=$("$PY" "$here/../benchmark/settings.py" "$HALF" "$4") || exit 1

finished() {
  grep -qs '^PIPE_DONE' "$log" && { [ -z "$CM_PY" ] || grep -q '^cm ' "$log"; } || return 1
  for r in ${RUNGS:-20}; do grep -q "^ratio N$r " "$log" || return 1; done
}
crashed() { finished && grep -qE '^crash (s2p|cm) (A1|A2|B1|B2)$' "$log" && ! grep -qsxF "$name" "$ROOT/rerun.txt"; }

while read -r file fs tau; do
  name=$(basename "$file") log=$ROOT/$(basename "$file").log
  ! finished || crashed || echo "$name is there, remove $log to run it again"
  while ! finished || crashed; do
    [ -f "$DATA/$HALF/$file.npy" ] || { echo "$DATA/$HALF/$file.npy is missing, fetch it first"; exit 1; }
    if crashed; then
      mkdir -p "$ROOT/first" && rm -rf "$ROOT/first/$name" && mv "$ROOT/$name" "$log" "$ROOT/first/" && echo "$name" >> "$ROOT/rerun.txt" || exit 1
    elif [ -f "$ROOT/rerun.txt" ] && { [ ! -f "$log" ] || grep -q '^PIPE_DONE' "$log"; }; then
      # a fresh start has its second run again, a second run that was stopped is still the second
      sed -i "/^$name\$/d" "$ROOT/rerun.txt"
    fi
    # nothing of a run that was stopped is used, its analyses may belong to other movies
    rm -rf "${ROOT:?}/$name"
    "${SCRIPTS:-$here}/test_batch.sh" "$DATA/$HALF/$file.npy" "$ROOT" "$fs" "$tau" < /dev/null && finished || { bad+=" $name"; rm -f "$ROOT/$name"/*.npy; break; }
  done
done <<< "$list"
[ -z "$bad" ] || { echo "failed, read their logs in $ROOT:$bad"; exit 1; }
