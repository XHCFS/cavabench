"""run suite2p on a .npy movie or a square crop of it
no registration and CPU only
prints ROI counts, time and peak memory
usage: s2p_run.py MOVIE.npy OUTDIR FS TAU [Y0 X0 SIZE]
SPATIAL_SCALE=N in the environment fixes the cell size where suite2p's estimate fails
an empty SPATIAL_SCALE counts as not set
"""
import os, re, sys, time
import numpy as np
import torch
import suite2p
from suite2p.io import BinaryFile
from suite2p.extraction import masks

# the filter size is 0 when most regions are a single pixel, and scipy refuses that
pct = masks.percentile_filter
masks.percentile_filter = lambda a, percentile, size: pct(a, percentile=percentile, size=max(1, size))

src, out, fs, tau = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
x = np.load(src, mmap_mode="r")
y0, x0, n = (int(v) for v in sys.argv[5:8]) if len(sys.argv) > 5 else (0, 0, None)
ly = x.shape[1] - y0 if n is None else n
lx = x.shape[2] - x0 if n is None else n
os.makedirs(out, exist_ok=True)
t0 = time.time()

# suite2p reads int16 frames
# uint16 movies stored with a 32768 offset (000454 rbp4) are shifted back by it
shift = 32768 if max(x[i:i + 50].max() for i in range(0, x.shape[0], 50)) > 32767 else 0
binf = os.path.join(out, "data.bin")
f = BinaryFile(ly, lx, binf, n_frames=x.shape[0], dtype="int16", write=True)
for i in range(0, x.shape[0], 50):
    b = np.asarray(x[i:i + 50, y0:y0 + ly, x0:x0 + lx]).astype(np.int32) - shift
    assert b.min() >= -32768 and b.max() <= 32767, "values outside int16"
    f[i:i + len(b)] = b.astype(np.int16)
f.close()

s = suite2p.default_settings()
s["fs"], s["tau"] = fs, tau
s["run"]["do_registration"] = 0
if os.environ.get("SPATIAL_SCALE"):
    s["detection"]["sparsery_settings"]["spatial_scale"] = int(os.environ["SPATIAL_SCALE"])
f = BinaryFile(ly, lx, binf, n_frames=x.shape[0], dtype="int16")
try:
    suite2p.pipeline(out, f, run_registration=False, settings=s, device=torch.device("cpu"))
except ValueError as e:
    # suite2p raises when it detects no ROI at all, like on the bioluminescent 001559 movies
    # empty outputs make that a movie with zero cells for every later step
    if "no ROIs were found" not in str(e):
        raise
    np.save(os.path.join(out, "stat.npy"), np.empty(0, dtype=object))
    np.save(os.path.join(out, "iscell.npy"), np.zeros((0, 2)))
    for n in "F", "Fneu", "spks":
        np.save(os.path.join(out, f"{n}.npy"), np.zeros((0, x.shape[0]), dtype=np.float32))
f.close()
os.remove(binf)

iscell = np.load(os.path.join(out, "iscell.npy"))
peak = re.search(r"VmHWM:\s+(\d+)", open("/proc/self/status").read()).group(1)
print(f"crop y0={y0} x0={x0} {ly}x{lx} frames={x.shape[0]} rois={len(iscell)} "
      f"iscell={int(iscell[:, 0].sum())} time={time.time() - t0:.0f}s peak={int(peak) // 1024}MB")
