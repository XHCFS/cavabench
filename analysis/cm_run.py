"""run CaImAn CNMF on a .npy movie with one fixed parameter set
writes OUTDIR in the layout s2p_compare.py reads
mask = footprint pixels at least 0.2 of the footprint's peak
trace = C + YrA, CaImAn's raw trace, with neuropil 0
spikes = S from its deconvolution
iscell = the components its evaluation accepts
prints component counts, time and peak memory
usage: cm_run.py MOVIE.npy OUTDIR FS TAU"""
import os, resource, sys, time
import numpy as np

# CaImAn reads relative paths from its own temp folder
src, out = map(os.path.abspath, sys.argv[1:3])
fs, tau = float(sys.argv[3]), float(sys.argv[4])
os.makedirs(out, exist_ok=True)
# a shared temp folder lets parallel runs overwrite each other's memmap
os.environ["CAIMAN_TEMP"] = out
import caiman as cm
from caiman.source_extraction.cnmf import cnmf, params
t0 = time.time()
mm = cm.save_memmap([src], base_name=os.path.join(out, "mm_"), order="C")
Yr, dims, T = cm.load_memmap(mm)
images = np.reshape(Yr.T, [T] + list(dims), order="F")
opts = params.CNMFParams(params_dict={
    "fr": fs, "decay_time": tau, "p": 1, "nb": 2, "gSig": [5, 5], "rf": 25, "stride": 10, "K": 6,
    "method_init": "greedy_roi", "merge_thr": 0.85, "only_init": True, "ssub": 1, "tsub": 1,
    "min_SNR": 2.5, "rval_thr": 0.85, "use_cnn": False})
_, dview, n = cm.cluster.setup_cluster(backend="multiprocessing", n_processes=2)
c = cnmf.CNMF(n, params=opts, dview=dview)
try:
    c.fit(images)
    c = c.refit(images, dview=dview)
    c.estimates.evaluate_components(images, c.params, dview=dview)
except ValueError as err:
    # its background start needs more pixels than a tiny frame has
    # such a movie is stored as one where CaImAn finds nothing
    if "n_components <= min(n_samples, n_features)" not in str(err):
        raise
    for n, x in ("stat", np.empty(0, object)), ("iscell", np.zeros((0, 1))), ("F", np.zeros((0, T))), ("Fneu", np.zeros((0, T))), ("spks", np.zeros((0, T))):
        np.save(f"{out}/{n}.npy", x)
    print(f"{src} CaImAn cannot start on {dims[0]}x{dims[1]} pixels, stored as no component")
    sys.exit()
cm.stop_server(dview=dview)
e = c.estimates
A = e.A.toarray()
stat = []
for k in range(A.shape[1]):
    # CaImAn flattens pixels in Fortran order
    a = A[:, k].reshape(dims, order="F")
    y, x = np.nonzero((a >= 0.2 * a.max()) & (a > 0))
    stat.append({"ypix": y, "xpix": x})
np.save(f"{out}/stat.npy", np.array(stat, dtype=object), allow_pickle=True)
np.save(f"{out}/F.npy", e.C + e.YrA)
np.save(f"{out}/Fneu.npy", np.zeros_like(e.C))
np.save(f"{out}/spks.npy", e.S)
ok = np.zeros(A.shape[1], bool)
ok[e.idx_components] = True
np.save(f"{out}/iscell.npy", ok[:, None].astype(float))
for f in os.listdir(out):
    if f.endswith(".mmap"):
        os.remove(os.path.join(out, f))
# masks must sit on bright pixels if the Fortran reshape is right
mean = images.mean(0)
inside = np.mean([mean[s["ypix"], s["xpix"]].mean() for s in stat])
print(f"{src} {dims[0]}x{dims[1]} frames={T} components={A.shape[1]} accepted={ok.sum()} "
      f"mask_mean/frame_mean={inside / mean.mean():.3f} time={time.time() - t0:.0f}s "
      f"peak={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024}MB")
