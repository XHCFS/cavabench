#!/bin/bash
# the store of one recording at several sizes, and its fair test, from the recording alone
# A1 = the recording plus a noise draw, A2 = the recording minus it
# B1 and B2 = the same with a second draw
# A2 is a second recording of A1, and B2 of B1
# their noise is drawn place by place, and `halves` lines say how much of it two halves share
# N20 and the others = A1 as the stores of one.py give it back
# RUNGS = "20 10 2 3 20.0 20.00" when not set
# prints `ratio N20 x` and `ratio exact x` from the files on disk, then the s2p, cm and fm lines
# a truth line reads the traces of A1's cells in the store against A2, whose noise neither A1 nor the store has seen
# an analysis folder that is already there is kept, KEEP names the folder with those of A1 to B2 and the hash of their A1
# PY, CM_PY, OMP_NUM_THREADS and JOBS as before, SEEDS = the two noise draws, "11 12" when not set
# EVERY = keep one frame in EVERY, 1 when not set, FS is then the rate that is left
# RA and RB = second recordings of A1 and B1 from the other detector, IN is NAME_L.npy and that one NAME_H.npy beside it
# usage: pipe.sh IN.npy DIR FS TAU
[ $# -eq 4 ] || { sed -n '2,/^# usage/p' "$0"; exit 1; }
T=$(dirname "$(realpath "$0")")/..; P=${PY:-python3}; IN=$(realpath "$1"); FS=$3; TAU=$4
mkdir -p "$2" && cd "$2" || exit 1
set -o pipefail
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-1}
run() { $P -c 'import resource, subprocess, sys, time
t = time.time(); r = subprocess.run(sys.argv[1:]).returncode
print("step", *[a.split("/")[-1] for a in sys.argv[2:5]], "peak MB", resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss // 1024, "s", round(time.time() - t))
sys.exit(r)' "$@"; }
pids=()
join() { for p in "${pids[@]}"; do wait $p || exit 1; done; pids=(); }
par() { "$@" & pids+=($!); [ ${#pids[@]} -lt ${JOBS:-1} ] || join; }
HI="${IN%_L.npy}_H.npy"
if [ "${EVERY:-1}" != 1 ]; then
  every='import numpy as np, sys; np.save(sys.argv[3], np.load(sys.argv[1], mmap_mode="r")[::int(sys.argv[2])])'
  $P -c "$every" "$IN" $EVERY in.npy && $P -c "$every" "$HI" $EVERY in_H.npy || exit 1
  IN=$PWD/in.npy HI=$PWD/in_H.npy
fi
RUNGS=${RUNGS:-20 10 2 3 20.0 20.00}
# an analysis that crashes leaves the line `crash PROGRAM MOVIE` and the run goes on
# on a line of its own, a progress bar may not have ended its line
s2p() { [ -f s$1/iscell.npy ] || run $P "$T/s2p_run.py" $1.npy s$1 $FS $TAU || printf '\ncrash s2p %s\n' $1; }
read s1 s2 <<< "${SEEDS:-11 12}"
for j in "A1 $s1" "A2 -$s1" "B1 $s2" "B2 -$s2"; do par run $P "$T/twin_noise.py" "$IN" ${j% *}.npy ${j#* } 0; done; join
for n in A B; do run $P "$T/halves.py" ${n}1.npy ${n}2.npy || exit 1; done
for j in "A 1$s1" "B 1$s2"; do par run $P "$T/real.py" "$IN" "$HI" ${j% *}1.npy R${j% *}.npy ${j#* }; done; join
for n in A B; do run $P "$T/halves.py" ${n}1.npy R$n.npy || exit 1; done
if [ -n "$KEEP" ] && grep -q "$(sha256sum A1.npy | cut -c1-64)" "$KEEP.log"; then
  for n in A1 A2 B1 B2; do cp -r "$KEEP/s$n" "$KEEP/c$n" . || exit 1; done; echo "kept analyses of $KEEP"
fi
for n in A1 A2 B1 B2 RA RB; do par s2p $n; done; join
exact() { run "$T/nbl" A1.npy A1.nbc && run "$T/nbl" -d A1.nbc A1.back && cmp A1.npy A1.back && rm A1.back; }
store() { run $P "$T/one.py" A1.npy N$1.npy $1 > N$1.txt && cat N$1.txt && s2p N$1; }
par exact; for r in $RUNGS; do par store $r; done; join
for n in $(printf 'N%s ' $RUNGS); do echo "ratio $n $(awk '/counted size/ {print $4}' $n.txt)"; done
$P -c 'import os, numpy as np; x = np.load("A1.npy", mmap_mode="r"); print("ratio exact", x.size * x.itemsize / os.path.getsize("A1.nbc"))' || exit 1
sha256sum A1.npy N*.npy
# CaImAn can hang when one of its workers dies, so a run gets two and a half hours and one more try
cm() {
  [ -f c$1/iscell.npy ] && return 0
  for i in 1 2; do timeout -k 9 150m $CM_PY "$T/cm_run.py" $1.npy c$1 $FS $TAU > c$1.log 2>&1 && return 0; rm -f c$1/*.mmap; done
  tail -3 c$1.log; printf '\ncrash cm %s\n' $1
}
[ -z "$CM_PY" ] || { for n in $(printf 'N%s ' $RUNGS) A1 A2 B1 B2 RA RB; do par cm $n; done; join; }
cells() { $P "$T/s2p_compare.py" $1 $2 2>&1 | grep '^cells'; }
line() {
  echo "s2p $2 $(cells s$1 s$2)"
  [ -z "$CM_PY" ] || echo "cm $2 $(cells c$1 c$2)"
  echo "fm $2 $($P "$T/fixed_mask.py" s$1 $1.npy $2.npy)"
}
for n in $(printf 'N%s ' $RUNGS); do
  echo "noise $n $($P "$T/pix_sd.py" A1.npy $n.npy)"; line A1 $n
  echo "truth $n $($P "$T/fixed_mask.py" sA1 A2.npy $n.npy 4 A1.npy)"
done
line A1 A2
line B1 B2
line A1 RA
line B1 RB
echo PIPE_DONE
