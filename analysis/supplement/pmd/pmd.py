"""PMD as its authors' program runs it on one movie, fastophys at 55e4ceb with the compression of its two-photon pipeline
30 = its defaults, its own test decides how many components a block keeps
31 = the most components a block for which the size is still at least 20 times, none refused
the size counted is that of the PMD paper, all values of the movie over the values of its two factors that are not 0
that is a file with 16 bits a value and free positions, the bytes of the program's own file are printed beside it
usage: pmd.py A1.npy OUT_DIR"""
import os, sys, time
import numpy as np, torch
from fastophys.compression import CompressDenoiseStrategy

m, out = np.load(sys.argv[1], mmap_mode="r"), sys.argv[2]
T, H, W = m.shape
x = np.asarray(m, np.float32)


def run(**kw):
    torch.manual_seed(0); np.random.seed(0)
    t = time.time()
    r = CompressDenoiseStrategy(block_sizes=(32, 32), device="cuda", **kw).compress(x)
    u, v = r.spatial_compressed.coalesce(), r.temporal_compressed
    size = m.size / (int((u.values() != 0).sum()) + int((v != 0).sum()))
    print(kw, "rank", v.shape[0], f"size {size:.4f}", "s", round(time.time() - t), flush=True)
    return r, size, time.time() - t


def keep(n, r, size, s, note):
    r.export(f"{out}/own.hdf5")
    own = os.path.getsize(f"{out}/own.hdf5")
    os.remove(f"{out}/own.hdf5")
    info = np.iinfo(m.dtype)
    o = np.lib.format.open_memmap(f"{out}/N{n}.npy", "w+", m.dtype, m.shape)
    for t in range(0, T, 100):
        y = r[t:min(t + 100, T)]
        o[t:t + 100] = np.clip(np.rint(y.detach().cpu().numpy().reshape(-1, H, W)), info.min, info.max)
    o.flush()
    open(f"{out}/N{n}.txt", "w").write(f"PMD {note}\nthe counted size {size:.4f}\nbytes of its own file {own} size {m.nbytes / own:.4f}\n"
                                       f"components {r.temporal_compressed.shape[0]}\nseconds {s:.0f} on {torch.cuda.get_device_name()}\n")


keep(30, *run(), "with the defaults of its two-photon pipeline")
at = lambda k: run(max_components=k, max_consecutive_failures=k + 1)
# the number is doubled until the file is too large, then the gap is halved
good, best = 1, at(1)
if best[1] >= 20:
    bad = 2
    while (r := at(bad))[1] >= 20:
        good, best, bad = bad, r, 2 * bad
    while bad - good > 1:
        k = (good + bad) // 2
        r = at(k)
        if r[1] >= 20:
            good, best = k, r
        else:
            bad = k
keep(31, *best, f"with {good} components a block, none refused")
