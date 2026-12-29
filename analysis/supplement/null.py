"""how often a second recording passes the fair rule when it stands in the place of the store
rule: JOURNAL.md, cycle 116, written before the numbers
the pairs a (A2 against A1) and b (B2 against B1) of every recording come from fair05.py and the frozen m_20.tsv
the fixed masks use the cells of Suite2p, so they share its coin
usage: null.py > null.txt"""
import sys
from pathlib import Path
from multiprocessing import Pool
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gate3b import FLOOR, boot
from fair05 import TEST, VAL, counts, share

DRAWS, SEED = 2000, 126
KEYS = [("s2p", m) for m in ("matched", "new", "corr", "f1")] + [("fm", "fm")] + [("cm", m) for m in ("matched", "new", "corr", "f1")]
FLOORS = np.array([FLOOR[m] for _, m in KEYS])
SIGN = np.array([-1 if m == "new" else 1 for _, m in KEYS])
CM = np.array([t == "cm" for t, _ in KEYS])
RESAMPLES = {}


def load(root, limit):
    # pairs of shape (files, 9, 2), nan where undefined
    # every m_*.tsv holds the same pairs
    frozen = {tuple(l.split()[:3]): [float(x) for x in l.split()[4:]] for l in open(f"{root}/m_N20.tsv").read().splitlines()[1:]}
    files = list(dict.fromkeys(k[0] for k in frozen))
    ab = np.array([[frozen[f, *k] for k in KEYS] for f in files])
    for i, f in enumerate(files):
        for j, (t, m) in enumerate(KEYS):
            if m in ("matched", "new"):
                pair = [share(counts(root, f, t, n), m, limit) for n in ("A2", "B2")]
                assert limit != 0.8 or np.allclose(pair, ab[i, j], atol=6e-5, equal_nan=True), (f, t, m)
                ab[i, j] = pair
    return ab


def passes(d, floor):
    # the test of gate3b.py without its sorting, which is too slow for this many draws
    d = np.round(d[~np.isnan(d)], 9)
    n = len(d)
    if n == 0:
        return False
    if n not in RESAMPLES:
        # the 10,000 resamples of boot() and how often each recording is in them
        index = np.random.default_rng(0).integers(0, n, (10000, n))
        RESAMPLES[n] = index, np.array([np.bincount(row, minlength=n) for row in index], np.float32)
    index, times = RESAMPLES[n]
    below = times @ (d < floor).astype(np.float32)
    # with exactly half its values below, the median of a resample can be on either side
    # the 2.5% point lies between the resamples of rank 249 and 250, counted from 0
    low, half = (below > n / 2).sum(), below == n / 2
    if low <= 250 <= low + half.sum():
        low += (np.median(d[index[half]], axis=1) < floor).sum()
        if low == 250:
            return boot(d)[1] >= floor
    return low < 250


def differences(ab, coin, way):
    # coin 0 puts pair a in the place of the store and coin 1 pair b, one entry for each recording and measure
    a, b = ab[..., 0], ab[..., 1]
    c = np.where(coin, b, a)
    if way == "store":
        # as metrics_tsv.py scores a store, no value although the original has cells counts as 0
        cells = np.where(coin, *(np.repeat(~np.isnan(ab[:, [0, 5], k]), (5, 4), axis=1) for k in (1, 0)))
        c = np.where(np.isnan(c) & cells, 0, c)
    mean = np.where(np.isnan(a), b, np.where(np.isnan(b), a, (a + b) / 2))
    d = (c - mean) * SIGN
    if way == "both":
        d[np.isnan(a) | np.isnan(b)] = np.nan
    if way == "zero":
        d[np.isnan(a) != np.isnan(b)] = 0
    return d


def count(ab, unit="program", way="both", factor=1, seed=SEED, draws=DRAWS):
    rng = np.random.default_rng(seed)
    out = np.zeros((draws, len(KEYS)), bool)
    for i in range(draws):
        if unit == "measure":
            coin = rng.random(ab.shape[:2]) < 0.5
        else:
            two = rng.random((len(ab), 2)) < 0.5
            coin = two[:, CM.astype(int)] if unit == "program" else two[:, :1].repeat(len(KEYS), 1)
        d = differences(ab, coin, way) * factor
        out[i] = [passes(d[:, j], FLOORS[j]) for j in range(len(KEYS))]
    return out


def show(title, p):
    every = p.all(1).sum()
    without = "  ".join(f"{np.delete(p, j, 1).all(1).mean():.3f}" for j in range(len(KEYS)))
    return (f"{title:44} all nine {every:4} of {len(p)} ({every / len(p):.2%})  Suite2p and masks {p[:, :5].all(1).mean():.3f}  CaImAn {p[:, 5:].all(1).mean():.3f}\n"
            "    each alone   " + "  ".join(f"{x:.3f}" for x in p.mean(0)) + "\n    all but this " + without)


def check():
    # passes() against gate3b.py itself, on differences with ties, gaps and values at the floor
    rng = np.random.default_rng(1)
    for i in range(300):
        d = np.round(rng.normal(0, 0.05, rng.integers(1, 41)), int(rng.integers(1, 4)))
        assert passes(d, -0.02) == (boot(np.round(d, 9))[1] >= -0.02), d


WAYS = [("one coin a recording and program", {}), ("  the same, seed 127", {"seed": 127}),
        ("  one pair undefined, left out by the coin", {"way": "chance"}), ("  one pair undefined, counts as 0", {"way": "zero"}),
        ("  one pair undefined, scored as a store", {"way": "store"}), ("one coin a recording", {"unit": "recording"}),
        ("one coin for every measure", {"unit": "measure"}), ("times sqrt 3, a third recording", {"factor": 3 ** .5}),
        ("  the same, one pair undefined counts as 0", {"factor": 3 ** .5, "way": "zero"}),
        ("times 2, one pair against the other", {"factor": 2})]


def job(a):
    root, limit, (title, how) = a
    return show(title, count(load(root, limit), **how))


if __name__ == "__main__":
    check()
    print("measures:", *(" ".join(k) for k in KEYS), sep=" | ")
    halves = [(n, r, x) for n, r in (("test", TEST), ("validation", VAL)) for x in (0.8, 0.5)]
    with Pool(3) as pool:
        texts = pool.imap(job, [(r, x, w) for _, r, x in halves for w in WAYS])
        for name, root, limit in halves:
            ab = load(root, limit)
            h = np.abs(ab[..., 0] - ab[..., 1]) / 2
            print(f"\n== {name} half, cells matched at {limit}, {len(ab)} recordings, both pairs defined on {(~np.isnan(ab).any(2)).sum(0)}")
            print("    median half difference of the pairs", *(f"{np.nanmedian(x):.3f}" for x in h.T))
            for _ in WAYS:
                print(next(texts), flush=True)
