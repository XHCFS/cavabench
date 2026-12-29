# Changes in plx against /home/lab/tmp/e111/pl

Every file except `pipe.sh` is a byte copy. This file lists every changed line of `pipe.sh` and why.

## Header

Old line 2 `# the store of one recording at several sizes, and its fair test, from the recording alone`
New: `# the store of one recording at several sizes, from the recording alone`
Why: this run stores X and reads it. It does not compare with a second recording.

Old lines 3-6 (A1/A2/B1/B2 noise draws and halves) replaced by
`# A1 = the recording itself, written as signed int16`
Why: no noise is drawn. A1 is the published recording.

Old line 8 `# RUNGS = "20 10 2 3 20.0 20.00" when not set`
New: `# RUNGS = "20" when not set`
Why: the reading stores at 20 times smaller.

Old line 10 truth-line comment removed. Why: there is no A2.

Old line 11 KEEP comment removed. Why: there are no analyses of noise halves to reuse.

Old line 12 dropped `SEEDS = the two noise draws, "11 12" when not set`. Why: no noise draw uses seeds.

## Body

Old `RUNGS=${RUNGS:-20 10 2 3 20.0 20.00}`
New `RUNGS=${RUNGS:-20}`
Why: only rung 20 is read.

Removed `read s1 s2 <<< "${SEEDS:-11 12}"`
Removed `for j in "A1 $s1" "A2 -$s1" "B1 $s2" "B2 -$s2"; do par run $P "$T/twin_noise.py" ...`
Why: A1 is a copy of the input. A2, B1 and B2 are not built.

Removed `for n in A B; do run $P "$T/halves.py" ${n}1.npy ${n}2.npy || exit 1; done`
Why: there are no halves.

Removed the KEEP block (`if [ -n "$KEEP" ] ... kept analyses of $KEEP`).
Why: nothing to keep from an earlier noise draw.

Removed `for n in A1 A2 B1 B2; do par s2p $n; done; join`
Why: Suite2p runs on A1 only, then on each store.

Added the int16 copy of the input to `A1.npy`:
```
# signed int16, the shift of s2p_run.py when a value sits above 32767
$P -c '...' "$IN" || exit 1
```
The copy uses the same 50-frame blocks and the same `max > 32767` then subtract 32768 rule as `s2p_run.py`. Values that already fit in int16 are kept. That is the dtype `twin_noise.py` writes for a uint16 movie with values at most 32767.

Added `s2p A1` after that copy.

CaImAn loop old: `A1 A2 B1 B2`
New: `A1`
Why: CaImAn runs on A1 and on the stores only.

Removed `echo "truth $n $($P "$T/fixed_mask.py" sA1 A2.npy $n.npy 4 A1.npy)"`
Why: truth needs A2.

Removed `line A1 A2` and `line B1 B2`
Why: those pairs are not built.

Kept in the same printed formats: `ratio`, `noise`, `s2p`, `cm`, `fm`, `crash`, `step`, `sha256sum`, `PIPE_DONE`.

Unchanged on purpose: argument check, EVERY thinning, `run`/`par`/`join`, `s2p`/`cm`/`cells`/`line`/`exact`/`store`, ratio and hash lines, CaImAn timeout and retry.
