"""Fit the Poisson-Gaussian noise model var = gain*mean + c per recording from a local .npy (frames, y, x)
noise variance per pixel is half the variance of successive-frame differences, which cancels slow signal
usage: noise_fit.py IN.npy [frames_per_block]"""
import sys
import numpy as np


def line_fit(mean, var):
    """robust line fit of var = gain*mean + c
    median variance in 30 bins of the mean
    then plain least squares over the bins
    returns gain, c and the correlation of the bin points
    all nan when fewer than 2 bins hold enough pixels"""
    edges = np.quantile(mean, np.linspace(0.02, 0.98, 31))
    idx = np.digitize(mean.ravel(), edges)
    pts = [(np.median(mean.ravel()[idx == i]), np.median(var.ravel()[idx == i])) for i in range(1, 31) if (idx == i).sum() > 10]
    if len(pts) < 2:
        return (float("nan"),) * 3
    x, y = np.array(pts).T
    return *np.polyfit(x, y, 1), np.corrcoef(x, y)[0, 1]


def diff_stats(path, blk, spectrum=False, sub=None):
    """per-pixel mean and noise variance from successive-frame differences
    with spectrum also the noise power spectrum summed over all differences
    None in its place without it
    with sub the statistics are of the movie minus the movie at sub"""
    T = len(np.load(path, mmap_mode="r"))
    s = d2 = psd = 0
    for t in range(0, T - 1, blk):
        # a fresh map per block so pages read earlier do not stay counted in this process's memory
        a = np.asarray(np.load(path, mmap_mode="r")[t:t + blk + 1], np.float64)
        if sub:
            a -= np.load(sub, mmap_mode="r")[t:t + blk + 1]
        d = np.diff(a, axis=0)
        s += a[:-1].sum(0); d2 += (d ** 2).sum(0)
        if spectrum:
            psd += (np.abs(np.fft.fft2(d)) ** 2).sum(0)
    return s / (T - 1), d2 / (T - 1) / 2, psd if spectrum else None


if __name__ == "__main__":
    from scipy.stats import poisson
    blk = int(sys.argv[2]) if len(sys.argv) > 2 else 500
    mean, var, _ = diff_stats(sys.argv[1], blk)
    T = len(np.load(sys.argv[1], mmap_mode="r"))
    gain, c, r = line_fit(mean, var)
    offset = -c / gain if gain > 0 else float("nan")
    # noise entropy if the signal were known exactly, in bits per pixel
    # a Gaussian of the same variance has the most entropy, so the true lossless ceiling is at least floor_ratio
    # far from the truth on sparse photon-counting data, where most pixels are zero
    floor = np.mean(0.5 * np.log2(2 * np.pi * np.e * np.maximum(var, 1 / (2 * np.pi * np.e))))
    # entropy of the photon counts alone scaled by the gain
    # taken at the median lambda of 64 quantile bins
    # independent detector noise only adds entropy
    # so this is the floor of the model when lambda is right
    pbits = 0.0 if gain > 0 else float("nan")
    lam = np.sort(np.maximum((mean - offset) / gain, 0).ravel())
    for b in np.array_split(lam, 64) if gain > 0 else []:
        med = b[len(b) // 2]
        h = 12 * np.sqrt(med) + 30
        n = np.arange(max(int(med - h), 0), int(med + h))
        k = np.rint(gain * n).astype(np.int64)
        pm = np.bincount(k - k[0], poisson.pmf(n, med))
        pm = pm[pm > 0]
        pbits += -(pm * np.log2(pm)).sum() * len(b) / lam.size
    print(f"{sys.argv[1]} frames={T} mean={mean.mean():.1f} gain={gain:.3f} c={c:.1f} zero_signal_level={offset:.1f} "
          f"line_r={r:.3f} floor_bits={floor:.2f} floor_ratio={16 / floor:.2f} poisson_bits={pbits:.2f} poisson_ratio={16 / pbits:.2f} photons_per_px_median={np.median((mean - offset) / gain) if gain > 0 else float('nan'):.1f}")
