#!/bin/bash
# the store of one recording at several sizes, from the recording alone
# A1 = the recording itself, written as signed int16
# N20 and the others = A1 as the stores of one.py give it back
# RUNGS = "20" when not set
# prints `ratio N20 x` and `ratio exact x` from the files on disk, then the s2p, cm and fm lines
# PY, CM_PY, OMP_NUM_THREADS and JOBS as before
# EVERY = keep one frame in EVERY, 1 when not set, FS is then the rate that is left
# usage: pipe.sh IN.npy DIR FS TAU
[ $# -eq 4 ] || { sed -n '2,/^# usage/p' "$0"; exit 1; }
T=$(dirname "$(realpath "$0")"); P=${PY:-python3}; IN=$(realpath "$1"); FS=$3; TAU=$4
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
if [ "${EVERY:-1}" != 1 ]; then
  $P -c 'import numpy as np, sys; np.save("in.npy", np.load(sys.argv[1], mmap_mode="r")[::int(sys.argv[2])])' "$IN" $EVERY || exit 1
  IN=$PWD/in.npy
fi
RUNGS=${RUNGS:-20}
# an analysis that crashes leaves the line `crash PROGRAM MOVIE` and the run goes on
# on a line of its own, a progress bar may not have ended its line
s2p() { [ -f s$1/iscell.npy ] || run $P "$T/s2p_run.py" $1.npy s$1 $FS $TAU || printf '\ncrash s2p %s\n' $1; }
# signed int16, the shift of s2p_run.py when a value sits above 32767
$P -c 'import numpy as np, sys
x = np.load(sys.argv[1], mmap_mode="r")
shift = 32768 if max(int(x[i:i + 50].max()) for i in range(0, x.shape[0], 50)) > 32767 else 0
out = np.lib.format.open_memmap("A1.npy", "w+", np.int16, x.shape)
for i in range(0, x.shape[0], 50):
    b = np.asarray(x[i:i + 50]).astype(np.int32) - shift
    assert b.min() >= -32768 and b.max() <= 32767, "values outside int16"
    out[i:i + len(b)] = b.astype(np.int16)
' "$IN" || exit 1
s2p A1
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
[ -z "$CM_PY" ] || { for n in $(printf 'N%s ' $RUNGS) A1; do par cm $n; done; join; }
cells() { $P "$T/s2p_compare.py" $1 $2 2>&1 | grep '^cells'; }
line() {
  echo "s2p $2 $(cells s$1 s$2)"
  [ -z "$CM_PY" ] || echo "cm $2 $(cells c$1 c$2)"
  echo "fm $2 $($P "$T/fixed_mask.py" s$1 $1.npy $2.npy)"
}
for n in $(printf 'N%s ' $RUNGS); do
  echo "noise $n $($P "$T/pix_sd.py" A1.npy $n.npy)"; line A1 $n
done
echo PIPE_DONE
