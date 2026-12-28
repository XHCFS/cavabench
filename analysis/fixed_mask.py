"""fixed-mask trace analysis: the same cell masks applied to two movies
masks are the regions suite2p classed as cells in A_DIR
each trace is the plain sum of a mask's pixels per frame, with no neuropil subtraction
prints the median and 2nd percentile of the per-cell correlation, per frame and summed over BIN frames
ceil is the correlation M1 would have with an independent recording of the same rate
it is 1 - noise variance / trace variance
the noise variance is read from successive-frame differences
it holds for noise white in time on a signal smooth from frame to frame
the binned ceil takes BIN x that noise variance against the binned trace variance
ceil2 is the same with the noise variance from second differences
that is var(x[t+1] - 2x[t] + x[t-1]) / 6
a slow signal biases it less
tkept is the share of M1's frame-to-frame trace variance that M2 copies
it is 1 - var(diff(M1 - M2)) / var(diff(M1)) per cell
printed as the median and the 98th percentile
a copy of M1's noise gives about 1 and an independent recording about -1
tvar is the median over cells of M2's trace variance against M1's
BIN is 4 when not given
with A1 given, M1 is the other fission half A2
A1 - M1 is then pure noise
k1, k4 and k16 are the share of A1's noise variance that M2 copies
on traces per frame and summed over 4 and 16 frames
each is the median over cells of 2 cov(M2 - S, A1 - M1) / var(A1 - M1)
S = (A1 + M1) / 2 is the halves' shared signal
it is taken out so it adds no sampling noise
fresh noise gives 0 and A1 itself gives 1
truth is the noise variance of M2's traces against the true signal, A1's own being 1
M1's noise is in neither A1 nor M2, so it adds the same to both of their distances from M1
printed as the median and the 98th percentile
usage: fixed_mask.py A_DIR M1.npy M2.npy [BIN [A1.npy]]"""
import sys
import numpy as np

assert len(sys.argv) in (4, 5, 6), __doc__
d, m1, m2 = sys.argv[1:4]
nb = int(sys.argv[4]) if len(sys.argv) > 4 else 4
c = np.load(f"{d}/iscell.npy")[:, 0] > 0
stat = np.load(f"{d}/stat.npy", allow_pickle=True)[c]


def traces(p):
    m = np.load(p, mmap_mode="r")
    idx = [s["ypix"].astype(np.int64) * m.shape[2] + s["xpix"] for s in stat]
    out = []
    for t in range(0, m.shape[0], 200):
        x = np.asarray(m[t:t + 200]).reshape(-1, m.shape[1] * m.shape[2])
        out.append(np.stack([x[:, i].sum(1, dtype=np.int64) for i in idx], 1))
    return np.concatenate(out).T.astype(np.float64)


def corr(a, b):
    return np.array([np.corrcoef(u, v)[0, 1] for u, v in zip(a, b)])


a, b = traces(m1), traces(m2)
n = a.shape[1] // nb * nb
r = corr(a, b)
ab = a[:, :n].reshape(len(a), -1, nb).sum(2)
rb = corr(ab, b[:, :n].reshape(len(b), -1, nb).sum(2))

q = lambda x: f"median={np.median(x):.4f} p2={np.percentile(x, 2):.4f}"
out = f"cells={len(a)} corr {q(r)} bin{nb} {q(rb)}"
for name, noise in ("ceil", np.diff(a).var(1) / 2), ("ceil2", np.diff(a, 2).var(1) / 6):
    out += f" {name} {q(1 - noise / a.var(1))} bin{nb} {q(1 - nb * noise / ab.var(1))}"
tk = 1 - np.diff(a - b).var(1) / np.diff(a).var(1)
out += f" tkept median={np.median(tk):.4f} p98={np.percentile(tk, 98):.4f} tvar={np.median(b.var(1) / a.var(1)):.4f}"
if len(sys.argv) > 5:
    a1 = traces(sys.argv[5])
    z, c = a1 - a, b - (a1 + a) / 2
    for k in 1, 4, 16:
        nk = a.shape[1] // k * k
        zb, bb = (x[:, :nk].reshape(len(x), -1, k).sum(2) for x in (z, c))
        zb, bb = zb - zb.mean(1, keepdims=True), bb - bb.mean(1, keepdims=True)
        out += f" k{k}={np.median(2 * (zb * bb).mean(1) / zb.var(1)):.4f}"
    tr = 2 * (b - a).var(1) / z.var(1) - 1
    out += f" truth median={np.median(tr):.4f} p98={np.percentile(tr, 98):.4f}"
print(out)
