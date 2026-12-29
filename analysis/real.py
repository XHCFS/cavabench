"""a second recording of A1 from the other detector that saw the same field at the same time
H is brought to the light of L by one line through their mean pictures, then noise is added until each pixel has the noise of A1, twice the variance of L
the noise is drawn with the spectrum local_noise.py reads from L
prints the line, how well the mean pictures agree, the share of the noise that is drawn, and what the two paths share of their noise
usage: real.py L.npy H.npy A1.npy OUT.npy SEED"""
import sys
import numpy as np
from local_noise import local_stats, third

low, high, a1, out, seed = sys.argv[1:]
l, h, ref = (np.load(p, mmap_mode="r") for p in (low, high, a1))
assert l.shape == h.shape == ref.shape
T = len(l)
mean = lambda a: sum(a[t:t + 100].sum(0, dtype=np.float64) for t in range(0, T, 100)) / T
ml, mh = mean(l), mean(h)
gain, off = np.polyfit(mh.ravel(), ml.ravel(), 1)
var_l, psd, _ = local_stats(low)
var_h = local_stats(high)[0]
add = 2 * var_l - gain ** 2 * var_h
sd, filt = np.sqrt(np.maximum(add, 0)), np.sqrt(psd / psd.mean())
info, rng = np.iinfo(ref.dtype), np.random.default_rng(int(seed))
o = np.lib.format.open_memmap(out, "w+", ref.dtype, ref.shape)
for t in range(0, T, 50):
    x = gain * h[t:t + 50].astype(np.float64) + off
    o[t:t + 50] = np.clip(np.rint(x + sd * np.fft.ifft2(np.fft.fft2(rng.standard_normal(x.shape)) * filt).real), info.min, info.max)
o.flush()
a = b = c = 0
for t in range(0, T - 3, 50):
    x, y = third(low, t), third(high, t)
    a, b, c = a + (x * y).sum(0, dtype=np.float64), b + (x * x).sum(0, dtype=np.float64), c + (y * y).sum(0, dtype=np.float64)
ok = (b > 0) & (c > 0)
got = local_stats(out)[0]
print(f"real gain {gain:.4f} offset {off:.1f} means correlate {np.corrcoef(ml.ravel(), mh.ravel())[0, 1]:.4f} drawn {np.median(add[ok] / (2 * var_l[ok])):.3f} "
      f"below nothing {np.mean(add < 0):.4f} noise of the paths correlates {np.median(a[ok] / np.sqrt(b[ok] * c[ok])):+.4f} variance over twice L's {np.median(got[ok] / (2 * var_l[ok])):.3f}")
