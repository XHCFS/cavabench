"""our store and what a lab could use today in place of it, by its number, for pipe.sh
10, 20, 40, 80 = our store at that many times smaller, written and read back by nbl as in the look
2 = the movie that both Anscombe codecs give back, dj-photon-codecs and atlab share the levels and differ in the coder
    gain and dark level are those noise_fit.py reads from the recording, both packages take them as parameters
    where the fitted gain is not positive it is the same as 3
3 = what the codecs of 2 promise, taken literally: every pixel in steps of half its own noise sd
    the formula of 2 is never finer than a third of a photon, which is coarser than the noise where light is scarce
    the size counted for 2 and 3 is that of atlab's coder, frame differences and zstd 19 over 100 frames, the other one is printed beside it
20.00 = x265 on the values, scaled to 12 bits, as the best quality that is at least 20 times smaller
20.0 = x265 on the values after the Anscombe transform with the gain of 2, where the noise is the same everywhere, not rounded before
usage: one.py A1.npy OUT.npy NUMBER"""
import os, subprocess, sys, tempfile
import numpy as np
import imagecodecs, zstandard
from anscombe_tables import make_anscombe_lookup, make_inverse_lookup
from noise_fit import diff_stats, line_fit

CHUNK = 100


def chunks(m):
    return (m[i:i + CHUNK] for i in range(0, len(m), CHUNK))


def levels(m, enc, dec, extra, sd):
    # both coders, chunk by chunk, decoded from their own bytes, extra = bytes the decoder needs besides
    small, big, err = extra, extra, 0
    for x in chunks(m):
        q = enc(x.astype(np.int32)).astype("<u2")
        d = q.copy()
        d[1:] -= q[:-1]
        z = zstandard.ZstdCompressor(level=19).compress(d.tobytes())
        b = imagecodecs.blosc_encode(q.tobytes(), level=5, compressor="zstd", shuffle="bitshuffle", typesize=2, numthreads=1)
        small, big = small + len(z), big + len(b)
        y = np.cumsum(np.frombuffer(zstandard.ZstdDecompressor().decompress(z), "<u2").reshape(q.shape), 0, dtype=np.uint16)
        assert (y == q).all() and imagecodecs.blosc_decode(b) == q.tobytes()
        v = np.rint(dec(y.astype(np.int32)))
        err = err + ((v - x) ** 2.0).sum(0)
        yield v
    print(f"blosc size {m.nbytes / big:.4f}")
    print(f"the counted size {m.nbytes / small:.4f}")
    # equal steps of s leave an error of s / sqrt 12
    print(f"step in noise sd {np.median(np.sqrt(12 * err / len(m))[sd > 0] / sd[sd > 0]):.4f}")


def video(m, enc, dec):
    # 12 bits is the most x265 takes, and it crashes on the smallest frames, so those are padded with their edge
    H, W = (max(64, -(-n // 8) * 8) for n in m.shape[1:])
    with tempfile.TemporaryDirectory(dir=".") as d:
        with open(d + "/in.raw", "wb") as f:
            for x in chunks(m):
                x = np.rint(enc(x.astype(np.int32))).astype("<u2")
                np.pad(x, ((0, 0), (0, H - x.shape[1]), (0, W - x.shape[2])), "edge").tofile(f)
        raw = ["-f", "rawvideo", "-pix_fmt", "gray12le", "-s", f"{W}x{H}"]
        ff = ["ffmpeg", "-v", "error", "-y"]
        def ratio(crf):
            subprocess.run([*ff, *raw, "-r", "30", "-i", d + "/in.raw", "-c:v", "libx265", "-preset", "medium", "-crf", f"{crf:.2f}",
                            "-x265-params", "pools=2:frame-threads=1:log-level=error", "-f", "hevc", f"{d}/{crf:.2f}"], check=True)
            r = m.nbytes / os.path.getsize(f"{d}/{crf:.2f}")
            print(f"crf {crf:.2f} ratio {r:.3f}", flush=True)
            return r
        # the ratio grows with the crf, a straight line through the logarithms of the two nearest points finds 20
        seen = {0.0: ratio(0.0), 51.0: ratio(51.0)}
        while True:
            under, over = [c for c in seen if seen[c] < 20], [c for c in seen if seen[c] >= 20]
            if not over:
                sys.exit("x265 cannot get there")
            best = min(over)
            if not under or seen[best] < 20.2 or best - max(under) < .015:
                break
            (c0, r0), (c1, r1) = sorted(seen.items(), key=lambda x: abs(np.log(x[1] / 20.1)))[:2]
            c = c0 + (c1 - c0) * np.log(20.1 / r0) / np.log(r1 / r0) if r1 != r0 else 0
            c = round(c, 2)
            if not max(under) < c < best or len(seen) % 4 == 3:
                c = round((max(under) + best) / 2, 2)
            seen[c] = ratio(c)
        size = os.path.getsize(f"{d}/{best:.2f}")
        subprocess.run([*ff, "-i", f"{d}/{best:.2f}", "-fps_mode", "passthrough", *raw, d + "/out.raw"], check=True)
        for y in chunks(np.memmap(d + "/out.raw", "<u2", "r").reshape(len(m), H, W)):
            yield dec(y[:, :m.shape[1], :m.shape[2]].astype(np.float64))
    print(f"the counted size {m.nbytes / size:.4f} at crf {best:.2f}")


if __name__ == "__main__":
    src, out, n = sys.argv[1:]
    m = np.load(src, mmap_mode="r")
    if n in ("10", "20", "40", "80"):
        nbl, f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nbl"), out[:-4] + ".nbl"
        subprocess.run([nbl, src, f, n], check=True)
        subprocess.run([nbl, "-d", f, out], check=True)
        # all digits, since 19.9999 is not 20
        print("the counted size", m.nbytes / os.path.getsize(f))
        sys.exit()
    assert n in ("2", "3", "20.0", "20.00"), n
    ends = [(int(c.min()), int(c.max())) for c in chunks(m)]
    lo, hi = min(e[0] for e in ends), max(e[1] for e in ends)
    mean, var, _ = diff_stats(src, 50)
    gain, c, _ = line_fit(mean, var)
    print(f"gain {gain:.4g} dark level {-c / gain:.1f} values {lo} to {hi}")
    dark, sd = int(round(-c / gain)) - lo, np.sqrt(var).astype(np.float32)
    if n in "23":
        if n == "2" and gain > 0:
            fwd = make_anscombe_lookup(gain, input_max=hi - lo, zero_level=dark, output_type="int64")
            fwd -= fwd.min()
            assert fwd.max() < 65536
            inv = make_inverse_lookup(fwd, output_type="int32")
            y = levels(m, lambda x: fwd[x - lo], lambda q: inv[q] + lo, 0, sd)
        else:
            # no step under one count, a pixel's step is stored as a number of 32 bits
            s = np.maximum(sd / 2, 1)
            y = levels(m, lambda x: np.rint((x - lo) / s), lambda q: q * s + lo, s.nbytes, sd)
    else:
        f = lambda x: x
        if n == "20.0" and gain > 0:
            f = lambda x: np.where(x < dark, (x - dark) / gain / np.sqrt(3 / 8), 2 * (np.sqrt(np.maximum(x - dark, 0) / gain + 3 / 8) - np.sqrt(3 / 8)))
        t = f(np.arange(hi - lo + 1.0))
        k = 4095 / (t[-1] - t[0])
        y = video(m, lambda x: (t[x - lo] - t[0]) * k, lambda v: np.interp(v / k + t[0], t, np.arange(len(t))) + lo)
    info = np.iinfo(m.dtype)
    o = np.lib.format.open_memmap(out, "w+", m.dtype, m.shape)
    i = 0
    for v in y:
        o[i:i + len(v)] = np.clip(np.rint(v), info.min, info.max)
        i += len(v)
