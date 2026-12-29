"""the noise of a recording as its own pixels show it, place by place
one spectrum for the whole frame, as diff_stats has it, also holds what flickers or moves between two frames in a few places
noise drawn from it is then too strong everywhere else at the size of a cell
here the variance of a pixel comes from third differences of its frames, which pass far less signal than first ones
the correlation of pixels comes from blocks of 16 by 16, each pixel over its own sd, and the median block counts
what pixels 6 to 8 apart still share in a block is flicker or a fast cell and no noise of a pixel, so it is taken off in that block
pixels more than 5 apart are drawn independent
what this leaves out stays in both halves and makes them more alike, so the rule gets stricter and not more lenient"""
import numpy as np
from scipy.fft import fft2, ifft2

B, N = 16, 1000


def third(path, t):
    # a fresh map per block so pages read earlier do not stay counted in this process's memory
    return np.diff(np.asarray(np.load(path, mmap_mode="r")[t:t + 53], np.float32), 3, axis=0) / np.float32(20 ** .5)


def local_stats(path):
    """noise variance of every pixel, the spectrum of the noise with a mean of 1 and the median share taken off"""
    T, H, W = np.load(path, mmap_mode="r").shape
    h, w = H // B, W // B
    var = sum((third(path, t) ** 2).sum(0, dtype=np.float64) for t in range(0, T - 3, 50)) / (T - 3)
    sd = np.sqrt(np.where(var > 0, var, np.inf)).astype(np.float32)
    whole = (var[:h * B, :w * B].reshape(h, B, w, B) > 0).all((1, 3)).ravel()
    p = 0
    for t in np.unique(np.linspace(0, max(T - 53, 0), min(N, T) // 50).astype(int)):
        z = (third(path, t) / sd)[:, :h * B, :w * B]
        z = z.reshape(-1, h, B, w, B).transpose(0, 1, 3, 2, 4).reshape(len(z), h * w, B, B)[:, whole]
        p = p + (np.abs(fft2(z, (2 * B, 2 * B))) ** 2).sum(0, dtype=np.float64)
    # mean product of two pixels of a block by their distance
    lag = np.fft.fftfreq(2 * B, 1 / (2 * B)).astype(int)
    pairs = np.maximum(B - np.abs(lag), 0)
    ac = ifft2(p).real / np.maximum(np.outer(pairs, pairs), 1)
    ac /= ac[:, :1, :1]
    far = np.maximum(np.abs(lag)[:, None], np.abs(lag))
    share = np.maximum(ac[:, (far >= 6) & (far <= 8)].mean(1), 0)
    ac = np.median((ac - share[:, None, None]) / (1 - share)[:, None, None], 0) * np.clip((6 - far) / 3, 0, 1)
    full = np.zeros((H, W))
    y, x = np.nonzero(far < 6)
    full[lag[y] % H, lag[x] % W] = ac[y, x]
    psd = np.maximum(fft2(full).real, 0)
    off = np.zeros(h * w)
    off[whole] = share
    off = np.pad(np.kron(off.reshape(h, w), np.ones((B, B))), ((0, H - h * B), (0, W - w * B)), "edge")
    return var * (1 - off), psd / psd.mean(), np.median(share)
