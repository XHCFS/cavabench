"""how much noise the two halves of a recording share, for sums over blocks of B pixels, by third differences of successive frames
0 is right, below 0 the drawn noise is too strong, above 0 they share more than two recordings would
median over the blocks and in brackets the 10th and 90th percentile
usage: halves.py A1.npy A2.npy"""
import sys
import numpy as np


def sums(x, b):
    H, W = x.shape[-2] // b * b, x.shape[-1] // b * b
    return x[..., :H, :W].reshape(*x.shape[:-2], H // b, b, W // b, b).sum((-3, -1))


a, b = (np.load(p, mmap_mode="r") for p in sys.argv[1:])
T, out = min(len(a), 2000), []
for B in 1, 4, 8, 16:
    xy = xx = yy = 0
    for t in range(0, T - 3, 50):
        x, y = (np.diff(sums(np.asarray(m[t:min(t + 53, T)], np.float32), B), 3, axis=0) for m in (a, b))
        xy, xx, yy = xy + (x * y).sum(0, dtype=np.float64), xx + (x * x).sum(0, dtype=np.float64), yy + (y * y).sum(0, dtype=np.float64)
    r = xy / np.sqrt(np.maximum(xx * yy, 1e-9))
    out.append(f"{B}: {np.median(r):+.3f} [{np.percentile(r, 10):+.3f} {np.percentile(r, 90):+.3f}]")
print("halves", *(p.split("/")[-1][:-4] for p in sys.argv[1:]), " | ".join(out))
