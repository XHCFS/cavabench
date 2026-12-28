"""compare two suite2p output folders (original A, decoded B) by the cells, traces and events they give
cells match one to one, highest overlap (IoU) first
matched and new count a pair from an overlap of 0.8
traces and events are compared over the pairs from 0.5, so that a movie that matches few cells is still read on many
usage: s2p_compare.py A_DIR B_DIR [all]
all counts every region suite2p detects (ROI) as a cell
so the classifier's choice is ignored"""
import sys
import numpy as np

assert len(sys.argv) in (3, 4) and sys.argv[3:] in ([], ["all"]), __doc__


def load(d):
    c = np.load(f"{d}/iscell.npy")[:, 0] > 0
    c |= sys.argv[3:] == ["all"]
    stat = np.load(f"{d}/stat.npy", allow_pickle=True)[c]
    pix = [set((s["ypix"].astype(np.int64) * 65536 + s["xpix"]).tolist()) for s in stat]
    f = np.load(f"{d}/F.npy")[c] - 0.7 * np.load(f"{d}/Fneu.npy")[c]
    return pix, f, np.load(f"{d}/spks.npy")[c]


def f1(a, b):
    # most one-to-one event pairs within one frame
    a, b = np.flatnonzero(a), np.flatnonzero(b)
    i = j = hit = 0
    while i < len(a) and j < len(b):
        if abs(a[i] - b[j]) <= 1:
            i, j, hit = i + 1, j + 1, hit + 1
        elif a[i] < b[j]:
            i += 1
        else:
            j += 1
    n = len(a) + len(b)
    return 2 * hit / n if n else 1.0


pa, fa, sa = load(sys.argv[1])
pb, fb, sb = load(sys.argv[2])
iou = sorted(((len(p & q) / len(p | q), i, j) for i, p in enumerate(pa) for j, q in enumerate(pb) if p & q), reverse=True)
ua, ub, pairs, same = set(), set(), [], 0
for v, i, j in iou:
    if v < 0.5:
        break
    if i not in ua and j not in ub:
        ua.add(i); ub.add(j); pairs.append((i, j)); same += v >= 0.8
na = len(pa)
if not pairs:
    sys.exit(f"cells A={na} B={len(pb)} matched=0 new={len(pb) / na:.4f}")
corr = np.array([np.corrcoef(fa[i], fb[j])[0, 1] for i, j in pairs])
ev = []
for i, j in pairs:
    thr = 0.2 * sa[i].max()
    ev.append(f1(sa[i] > thr, sb[j] > thr))
ev = np.array(ev)
print(f"cells A={na} B={len(pb)} matched={same / na:.4f} new={(len(pb) - same) / na:.4f} pairs={len(pairs)} "
      f"corr median={np.median(corr):.4f} p2={np.percentile(corr, 2):.4f} min={corr.min():.4f} "
      f"event_f1 median={np.median(ev):.4f} p2={np.percentile(ev, 2):.4f}")
