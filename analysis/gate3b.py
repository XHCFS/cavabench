"""Gate 3b verdict over the test half from per-file numbers
METRICS.tsv rows: file tool metric store a b, metric one of matched new corr f1 fm, nan where undefined
store = the decoded movie against the movie it was stored from
a and b = a second recording against its own first one, for two independent pairs
d = store minus the mean of the defined pairs, sign flipped for new so higher is always better
a file without a store value or without any pair has no d for that metric and is counted as left out
RATIOS.tsv rows: file ratio
pass when the median ratio is at least SIZE, 20 when not given, and every metric's median d has a 95% bootstrap lower bound at least its floor
a metric with no defined file fails
bootstrap over files, 10,000 resamples, seed 0
usage: gate3b.py METRICS.tsv RATIOS.tsv [SIZE]"""
import sys
import numpy as np

FLOOR = {"matched": -0.02, "new": -0.02, "f1": -0.02, "corr": -0.005, "fm": -0.005}


def gap(metric, store, *pairs):
    # nan when the store or every pair is undefined
    # rounded, so a gap that sits on its floor passes
    p = [x for x in pairs if x == x]
    return round((store - sum(p) / len(p)) * (-1 if metric == "new" else 1), 9) if p else float("nan")


def boot(v):
    rng = np.random.default_rng(0)
    m = np.median(v[rng.integers(0, len(v), (10000, len(v)))], axis=1)
    return np.median(v), *np.percentile(m, [2.5, 97.5])


if __name__ == "__main__":
    assert len(sys.argv) in (3, 4), __doc__
    size = float(sys.argv[3]) if len(sys.argv) == 4 else 20
    rows = [l.split() for l in open(sys.argv[1]) if l.strip() and not l.startswith("file")]
    ok = True
    for tool, metric in sorted({(r[1], r[2]) for r in rows}):
        assert metric in FLOOR, metric
        d = np.array([gap(metric, *map(float, r[3:6])) for r in rows if (r[1], r[2]) == (tool, metric)])
        left, d = np.isnan(d).sum(), d[~np.isnan(d)]
        if len(d) == 0:
            print(f"{tool} {metric} no defined files, left out {left} FAIL")
            ok = False
            continue
        med, lo, hi = boot(d)
        good = lo >= FLOOR[metric]
        ok &= good
        print(f"{tool} {metric} files {len(d)} left out {left} median d {med:+.4f} [{lo:+.4f}, {hi:+.4f}] floor {FLOOR[metric]} {'pass' if good else 'FAIL'}")
    r = np.array([float(l.split()[1]) for l in open(sys.argv[2]) if l.strip() and not l.startswith("file")])
    med, lo, hi = boot(r)
    ok &= med >= size
    print(f"ratio files {len(r)} median {med:.2f}x [{lo:.2f}, {hi:.2f}] bar {size:g}x {'pass' if med >= size else 'FAIL'}")
    print("GATE3B", "PASS" if ok else "FAIL")
