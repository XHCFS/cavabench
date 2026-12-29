"""replace a movie's noise with a fresh draw of the same statistics
signal = centred running mean of W frames
noise = Gaussian with the movie's per-pixel noise variance x (1 - 1/W) and its spatial power spectrum
both as local_noise.py reads them, place by place, so the noise is nowhere stronger than the recording's own
the running mean keeps 1/W of the noise variance
with it the total matches the movie's
prints gain, per-pixel sd and neighbour correlations of the input and the output
the noise left in the running mean changes little from frame to frame
these measures miss it
their expected ratio is then sqrt(1 - 1/W), 0.976 at W = 21
Gaussian twins hold only for analog detectors with dense noise, not for sparse photon-counting data
with MU.npy the signal is that movie instead of the running mean
the noise then gets the variance and spectrum of the residual IN - MU
so it only fills the noise the signal movie left out
kept is the median share of the movie's noise variance that MU keeps
W = 0 keeps the movie itself as the signal and adds noise of its full variance
a negative SEED subtracts the draw of |SEED| instead
for one SEED, X + e and X - e each have twice the noise variance under the model
their noise is independent when the original noise and the independent draw e
are jointly Gaussian with matching covariance (Gaussian data fission)
estimating covariance from the same movie leaves dependence
matching pixel variances and one block size alone does not establish independence
halves of different seeds share the movie's own noise, a correlation of one half
the halves of an unsigned movie are signed when some pixels sit near 0
an unsigned half would cut their noise off below 0
a movie with values above 32767 stays unsigned
usage: twin_noise.py IN.npy OUT.npy SEED [W [MU.npy]]"""
import os, resource, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from local_noise import local_stats
from noise_fit import diff_stats, line_fit

src, dst, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
W = int(sys.argv[4]) if len(sys.argv) > 4 else 21
mu_src = sys.argv[5] if len(sys.argv) > 5 else None
m = np.load(src, mmap_mode="r")
T, ly, lx = m.shape
assert W == 0 and not mu_src, "only the two halves of a recording are drawn with this noise"
assert not mu_src or np.load(mu_src, mmap_mode="r").shape == m.shape, "MU must have the shape of IN"
B, h = 50, W // 2


def frames(path, a, b):
    # a fresh map per block so pages read earlier do not stay counted in this process's memory
    return np.asarray(np.load(path, mmap_mode="r")[max(a, 0):min(b, T)], np.float64)


def summary(mean, var, psd):
    # how alike the noise of side-by-side pixels is along x and along y
    # read from the spectrum
    ac = np.fft.ifft2(psd).real
    return line_fit(mean, var)[0], ac[0, 1] / ac[0, 0], ac[1, 0] / ac[0, 0]


mean, var, psd = diff_stats(src, B, True)
var_n, psd_n, common = local_stats(src)
# filter that turns white noise of variance 1 into noise with this spectrum and variance 1
filt = np.sqrt(psd_n / psd_n.mean())
sd = np.sqrt(var_n)
signed = W == 0 and m.dtype == np.uint16 and (mean < 6 * sd).any() and max(np.load(src, mmap_mode="r")[t:t + B].max() for t in range(0, T, B)) <= 32767
dtype = np.dtype(np.int16) if signed else m.dtype
info = np.iinfo(dtype)
rng, sign = np.random.default_rng(abs(seed)), -1 if seed < 0 else 1
out = open(dst, "wb")
np.lib.format.write_array_header_1_0(out, {"descr": dtype.str, "fortran_order": False, "shape": m.shape})
for t in range(0, T, B):
    if mu_src:
        mu = frames(mu_src, t, t + B)
    else:
        a = frames(src, t - h, t + B + h)
        c = np.concatenate([np.zeros((1, ly, lx)), np.cumsum(a, 0)])
        lo = np.arange(t, min(t + B, T)) - max(t - h, 0)
        # windows are cut at the ends of the movie
        first, last = np.maximum(lo - h, 0), np.minimum(lo + h + 1, len(a))
        mu = (c[last] - c[first]) / (last - first)[:, None, None]
    z = np.fft.ifft2(np.fft.fft2(rng.standard_normal(mu.shape)) * filt).real
    np.clip(np.rint(mu + sign * sd * z), info.min, info.max).astype(dtype).tofile(out)
out.close()
mean2, var2, psd2 = diff_stats(dst, B, True)
g0, cx0, cy0 = summary(mean, var, psd)
g1, cx1, cy1 = summary(mean2, var2, psd2)
pix = np.median(np.sqrt(var2[var > 0] / var[var > 0]))
kept = np.median(1 - var_n[var > 0] / var[var > 0]) if mu_src else float("nan")
print(f"{src} seed={seed} W={W} gain={g0:.3f}->{g1:.3f} corr_x={cx0:.3f}->{cx1:.3f} corr_y={cy0:.3f}->{cy1:.3f} "
      f"pix_sd_ratio_median={pix:.4f} common={common:.4f} peak={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024}MB")
