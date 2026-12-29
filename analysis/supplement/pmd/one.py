"""the movies PMD and Necoda gave back, by their number, for pipe.sh
30 and 31 = PMD, 40 and 41 = Necoda, unpacked from the output of the kernel that ran them on this very A1
32 and 42 = 30 and 40 with the noise they took out drawn again
every pixel gets the variance its own movie lost, with the spectrum local_noise.py reads from A1
where a codec has no movie of this recording A1 itself is copied without a size, and read_pn.py leaves it out
usage: one.py A1.npy OUT.npy NUMBER"""
import glob, hashlib, os, shutil, subprocess, sys
import numpy as np
from local_noise import local_stats, third

src, out, n = sys.argv[1:]
k = {"32": "30", "42": "40"}.get(n, n)
found = glob.glob(f"{os.environ.get('PN', '/kaggle/input')}/**/{os.path.basename(os.getcwd())}.dec/N{k}.npy.zst", recursive=True)
assert len(found) < 2, found
if not found:
    print("no movie of this codec")
    shutil.copy(src, out)
    sys.exit()
d = os.path.dirname(found[0])
with open(src, "rb") as f:
    assert hashlib.file_digest(f, "sha256").hexdigest() == open(d + "/A1.sha256").read()[:64], "stored from another A1"
print(open(f"{d}/N{k}.txt").read(), end="")
subprocess.run(["zstd", "-d", "-q", "-f", f"{d}/N{k}.npy.zst", "-o", out], check=True)
y = np.load(out, mmap_mode="r+")
m = np.load(src, mmap_mode="r")
assert y.shape == m.shape and y.dtype == m.dtype
if n != k:
    T = len(y)
    var, psd, _ = local_stats(src)
    left = sum((third(out, t) ** 2).sum(0, dtype=np.float64) for t in range(0, T - 3, 50)) / (T - 3)
    sd, filt = np.sqrt(np.maximum(var - left, 0)), np.sqrt(psd / psd.mean())
    rng, info = np.random.default_rng(0), np.iinfo(y.dtype)
    for t in range(0, T, 50):
        z = np.fft.ifft2(np.fft.fft2(rng.standard_normal(y[t:t + 50].shape)) * filt).real
        y[t:t + 50] = np.clip(np.rint(y[t:t + 50] + sd * z), info.min, info.max)
    y.flush()
    print(f"noise variance left in the movie {np.median(left[var > 0] / var[var > 0]):.4f} of A1's, the rest drawn again")
