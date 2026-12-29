"""the codecs of today under the fair rule on the test half, by the rule in JOURNAL.md c109, 07:28
N1 = the movie of both Anscombe codecs, N20 = x265 on the values, N20.0 = x265 on Anscombe levels
ROOT holds NAME.log beside NAME/ for the 40 recordings, its N20 is not our store
usage: read_bl.py ROOT"""
import re, subprocess, sys
import numpy as np
P, LOOK, NAMES = "/home/lab/tmp/e103/pl11", "/home/lab/tmp/e108/look/root", "/home/lab/tmp/e103/look/names40.txt"
sys.path.insert(0, P)
from gate3b import FLOOR, boot, gap


def table(path):
    d = {}
    for l in open(path).read().splitlines()[1:]:
        f, t, k, *x = l.split("\t")
        d.setdefault((t, k), {})[f] = gap(k, *map(float, x))
    return d


def nine(d, names):
    # the median of every measure with its interval, and how many of the nine hold
    held = 0
    for (t, k), x in d.items():
        x = np.array([x[f] for f in names]); x = x[~np.isnan(x)]
        m, lo, hi = boot(x)
        held += lo >= FLOOR[k]
        print(f"  {t:3s} {k:8s} {len(x):2d} files median d {m:+.4f} [{lo:+.4f}, {hi:+.4f}] floor {FLOOR[k]} {'pass' if lo >= FLOOR[k] else 'FAIL'}")
    print(f"  {held} of nine hold")
    return held


def size(what, x):
    print("  %s median %.2f [%.2f, %.2f]" % (what, *boot(x)), f"range {x.min():.2f} to {x.max():.2f}")


def main(root):
    names = open(NAMES).read().split()
    assert len(names) == 40
    logs = {n: open(f"{root}/{n}.log").read() for n in names}
    a1 = lambda s: re.search(r"^([0-9a-f]{64})  A1\.npy$", s, re.M).group(1)
    other = [n for n in names if a1(logs[n]) != a1(open(f"{LOOK}/{n}.log").read())]
    if other:
        sys.exit(f"A1 is not that of the look: {other}")
    exact = [n for n in names if "no fit:" in logs[n]]
    print("A1 is that of the look on all 40. The package cannot read the noise of", len(exact), exact)
    ours, held = table(LOOK + "/m_N20.tsv"), {}
    for r, what in ("N1", "the Anscombe codecs"), ("N20", "x265 on the values"), ("N20.0", "x265 on Anscombe levels"):
        subprocess.run([sys.executable, "-B", P + "/metrics_tsv.py", root, NAMES, f"{root}/m_{r}.tsv", f"{root}/r_{r}.tsv", r], check=True)
        d = table(f"{root}/m_{r}.tsv")
        print(f"\n{what}, all 40")
        s = np.array([float(l.split("\t")[1]) for l in open(f"{root}/r_{r}.tsv").read().splitlines()[1:]])
        held[r] = nine(d, names)
        if r == "N1":
            size("size of atlab", s)
            size("size of dj-photon-codecs", np.array([float(re.search(r"^blosc size (\S+)", logs[n], re.M).group(1)) for n in names]))
            print(f"{what}, without the {len(exact)} that are kept exactly")
            held["N1 read"] = nine(d, [n for n in names if n not in exact])
        else:
            size("size", s)
            print("  all ten conditions", "PASS" if held[r] == 9 and np.median(s) >= 20 else "FAIL")
            print("  our store at 20 times less x265, paired, decides nothing")
            for (t, k), x in d.items():
                x = np.array([ours[t, k][n] - x[n] for n in names]); x = x[~np.isnan(x)]
                print("  %3s %-8s %2d files %+.4f [%+.4f, %+.4f]" % (t, k, len(x), *boot(x)))
    return exact, held


if __name__ == "__main__":
    main(sys.argv[1])
