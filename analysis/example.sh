#!/bin/bash
# what figures/example.py reads: one validation recording, its second recording and the store at 20 times, with suite2p on each
# stops when a movie or a file is not the published one
# the second recording has the first noise, like the published runs of the validation recordings
# usage: example.sh NAME.npy DIR   PY is the python with suite2p
[ $# -eq 2 ] || { sed -n '2,/^# usage/p' "$0"; exit 1; }
set -e -o pipefail
P=$(dirname "$(realpath "$0")") IN=$(realpath "$1") NAME=$(basename "$1" .npy)
. "$P/python.sh"
export OMP_NUM_THREADS=1
read -r _ FS TAU <<< "$("$PY" "$P/../benchmark/settings.py" validation "$NAME")"
mkdir -p "$2"; cd "$2"
PYTHONPATH="$P" "$PY" "$P/historical/twin_noise.py" "$IN" A1.npy 11 0
PYTHONPATH="$P" "$PY" "$P/historical/twin_noise.py" "$IN" A2.npy -11 0
"$P/nbl" A1.npy N20.nbl 20
"$P/nbl" -d N20.nbl N20.npy
for f in A1.npy N20.nbl N20.npy; do
  grep -qxF "$NAME	$f	$(sha256sum $f | cut -c1-64)" "$P/../results/historical/choice/sha256.tsv" || { echo "$f is not the published one"; exit 1; }
done
# one after the other, each needs more than 1 GB
for n in A1 N20 A2; do "$PY" "$P/s2p_run.py" $n.npy s$n "$FS" "$TAU" | tail -1; done
