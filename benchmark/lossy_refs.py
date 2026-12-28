"""Anscombe "effectively lossless" reference codecs on frozen .npy recordings
anscombe_blosc is dj-photon-codecs: Anscombe levels then Blosc zstd 5 bitshuffle
atlab_diff_zstd is the atlab notebook: the same levels then frame differences and zstd -19
both use chunks of 100 frames and the anscombe_transform package's own tables
gain and zero come from the package's estimator on the first frames
one CSV row per file and codec
rows already in the CSV are skipped so a stopped run resumes
usage: lossy_refs.py OUT.csv CODEC[,CODEC...] FILE..."""
import csv, os, resource, sys, time
import numpy as np
import numcodecs
from anscombe_transform.estimate import compute_conversion_gain
from anscombe_transform.codec import make_anscombe_lookup, make_inverse_lookup

T = 100  # frames per chunk like dj-photon-codecs
FIT_PIXELS = 8 << 20  # most pixels the gain fit sees because the estimator copies them several times
BLOSC = numcodecs.Blosc("zstd", 5, numcodecs.Blosc.BITSHUFFLE)
ZSTD = numcodecs.Zstd(19)

def chunks(path, n):
    for t in range(0, n, T):
        # a fresh map per chunk so pages read earlier do not stay counted in this process's memory
        yield np.load(path, mmap_mode="r")[t:t + T].astype(np.int32)

def tables(path, m):
    ends = [(int(c.min()), int(c.max())) for c in chunks(path, len(m))]
    lo = min(e[0] for e in ends)
    hi = max(e[1] for e in ends) - lo
    n = max(2, FIT_PIXELS // m[0].size)
    fit = compute_conversion_gain(np.asarray(m[:n]).astype(np.int32) - lo)
    gain, zero = fit["conversion_gain"], int(round(fit["zero_level"]))
    if not gain > 0:
        return lo, gain, zero, None, None
    fwd = make_anscombe_lookup(gain, input_max=hi, zero_level=zero, output_type="uint16")
    if (np.diff(fwd.astype(np.int64)) < 0).any():
        return lo, gain, zero, "lut_overflow", None
    return lo, gain, zero, fwd, make_inverse_lookup(fwd, output_type="int32")

def encode(q, codec):
    if codec == "anscombe_blosc":
        return BLOSC.encode(q.astype("<u2"))
    d = q.copy()
    d[1:] -= q[:-1]  # wraps mod 2**16 and the cumulative sum in decode undoes it
    return ZSTD.encode(d)

def decode(z, codec, shape):
    q = np.frombuffer(BLOSC.decode(z) if codec == "anscombe_blosc" else ZSTD.decode(z), "<u2").reshape(shape)
    return q if codec == "anscombe_blosc" else np.cumsum(q, 0, dtype=np.uint16)

def measure(path, codec):
    m = np.load(path, mmap_mode="r")
    try:
        lo, gain, zero, fwd, inv = tables(path, m)
    except AssertionError:
        return m.nbytes, "fit_failed", (None,) * 9
    if not isinstance(fwd, np.ndarray):
        return m.nbytes, fwd or "fit_failed", (gain, zero) + (None,) * 7
    size, enc, dec, se, sd, worst, pairs = 0, 0.0, 0.0, 0.0, 0.0, 0, 0
    prev = None
    for x in chunks(path, len(m)):
        x -= lo
        t = time.time(); z = encode(fwd[x], codec); enc += time.time() - t
        t = time.time(); y = inv[decode(z, codec, x.shape)]; dec += time.time() - t
        size += len(z)
        # a few frames at a time keeps the int64 copies small
        for i in range(0, len(x), 10):
            e = (y[i:i + 10] - x[i:i + 10]).astype(np.int64)
            se += float((e * e).sum()); worst = max(worst, int(np.abs(e).max()))
            both = x[i:i + 10] if prev is None else np.concatenate([prev, x[i:i + 10]])
            sd += float((np.diff(both, axis=0).astype(np.int64) ** 2).sum()); pairs += both[1:].size
            prev = both[-1:]
    rmse, noise = (se / m.size) ** 0.5, (sd / pairs / 2) ** 0.5
    up = 100 * ((1 + (rmse / noise) ** 2) ** 0.5 - 1)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
    return m.nbytes, size, (gain, zero, enc, dec, peak, rmse, noise, up, worst)

def main():
    out, codecs, files = sys.argv[1], sys.argv[2].split(","), sys.argv[3:]
    fresh = not os.path.exists(out) or os.path.getsize(out) == 0
    done = set() if fresh else {(r["file"], r["codec"]) for r in csv.DictReader(open(out))}
    cols = ["file", "codec", "raw_bytes", "comp_bytes", "ratio", "gain", "zero", "enc_s", "dec_s", "peak_mb", "rmse", "noise_sd", "noise_up_pct", "max_err"]
    with open(out, "a", newline="") as f:
        w = csv.writer(f)
        if fresh:
            w.writerow(cols)
        for codec in codecs:
            for path in files:
                if (path, codec) in done:
                    continue
                raw, size, vals = measure(path, codec)
                ratio = f"{raw / size:.4f}" if isinstance(size, int) else ""
                row = [path, codec, raw, size, ratio] + ["" if v is None else f"{v:.4g}" if isinstance(v, float) else v for v in vals]
                w.writerow(row)
                f.flush()
                print(*row[1:2], *row[4:], flush=True)

if __name__ == "__main__":
    main()
