"""the fair rule with cells matched at a mask overlap of 0.5 in place of 0.8
rule: JOURNAL.md, cycle 115, written before these numbers
only cells found again and new cells depend on the limit, for suite2p (s2p) and CaImAn (cm)
counts come from the logs of pipe.sh and the cells from iscell.npy, pairs= is the number of cells found again at 0.5
at 0.8 every value must agree with the frozen m_*.tsv, or the program stops
usage: fair05.py > fair05.txt"""
import re
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[2] / "results"
TEST, VAL = R / "look_corrected", R / "choice_corrected"
STORES = [(TEST, "20", "our store at 20 times"), (TEST, "10", "our store at 10 times"), (TEST, "2", "Anscombe codec"), (TEST, "3", "steps of half the noise"),
          (TEST, "20.0", "x265 on the transform"), (TEST, "20.00", "x265 on the values"),
          (VAL, "20", "our store at 20 times"), (VAL, "40", "our store at 40 times"), (VAL, "80", "our store at 80 times")]
MEASURES = [(t, m) for t in ("s2p", "cm") for m in ("matched", "new")]
FLOOR = -0.02
# the 31 of the test half, without the two recorded with the laser blocked, sub- is dandi 001565
TWO_PHOTON = ("d000168", "d000454", "d000727", "sub-")


def counts(root, f, tool, name):
    # cells of the reference, cells of the movie, found again at 0.8 and at 0.5, None without a reference cell
    ref = "B1" if name == "B2" else "A1"
    a = int((np.load(f"{root}/logs/{f}/{tool[0]}{ref}/iscell.npy")[:, 0] > 0).sum())
    line, = re.findall(rf"^{tool} {re.escape(name)}(?: (.*))?$", open(f"{root}/logs/{f}.log").read(), re.M)
    if a == 0:
        return None
    w = dict(re.findall(r"(\w+)=(\S+)", line))
    assert int(w["A"]) == a, (f, tool, name)
    return a, int(w["B"]), round(float(w["matched"]) * a), int(w.get("pairs", 0))


def share(c, metric, limit):
    if c is None:
        return np.nan
    k = c[2] if limit == 0.8 else c[3]
    return k / c[0] if metric == "matched" else (c[1] - k) / c[0]


def interval(d, seed=0):
    m = np.median(d[np.random.default_rng(seed).integers(0, len(d), (10000, len(d)))], axis=1)
    return np.percentile(m, 2.5), np.percentile(m, 97.5)


def verdict(d):
    lo, hi = interval(d)
    return f"{len(d):2} files, median {np.median(d):+.4f} [{lo:+.4f}, {hi:+.4f}] {'pass' if round(lo, 9) >= FLOOR else 'FAIL'}"


def read(root, rung):
    # {(tool, metric, limit): [(file, d, cells of A1, cells of B1)]} in the order of the frozen table
    suffix = "N" + rung if rung in ("10","20","40","80") else rung
    frozen = {tuple(l.split()[:3]): [float(x) for x in l.split()[3:]] for l in open(f"{root}/m_{suffix}.tsv").read().splitlines()[1:]}
    used = {l.split()[0]: l.split()[2] for l in open(f"{root}/r_{suffix}.tsv").read().splitlines()[1:]}
    assert root != TEST or (len(used), sum(f.startswith(TWO_PHOTON) for f in used)) == (40, 31)
    out = {(t, m, x): [] for t, m in MEASURES for x in (0.8, 0.5)}
    for f in used:
        log = open(f"{root}/logs/{f}.log").read()
        assert "PIPE_DONE" in log and not re.search("^crash ", log, re.M), f
        for tool in ("s2p", "cm"):
            c = {n: counts(root, f, tool, n) for n in ("N" + rung, "A2", "B2")}
            for metric in ("matched", "new"):
                for x in (0.8, 0.5):
                    s, a, b = (share(c[n], metric, x) for n in c)
                    if used[f] == "exact" and s == s:
                        s = float(metric == "matched")
                    if x == 0.8:
                        assert np.allclose((s, a, b), frozen[f, tool, metric], atol=6e-5, equal_nan=True), (f, tool, metric, s, a, b)
                    pair = [v for v in (a, b) if v == v]
                    if s == s and pair:
                        d = (s - np.mean(pair)) * (1 if metric == "matched" else -1)
                        out[tool, metric, x].append((f, d, c["A2"][0], c["B2"][0] if c["B2"] else 0))
    return out, sorted(used.values()).count("exact")


if __name__ == "__main__":
    for root, rung, title in STORES:
        got, exact = read(root, rung)
        print(f"\n== {title} ({rung}), {'test' if root == TEST else 'validation'} half, stored exactly: {exact}")
        for tool, metric in MEASURES:
            for x in (0.8, 0.5):
                print(f"  {tool:3} {metric:7} at {x}: {verdict(np.array([r[1] for r in got[tool, metric, x]]))}")
            rows = got[tool, metric, 0.5]
            d = np.array([r[1] for r in rows])
            print("      every recording, lowest first:", *(f"{v:+.3f}" for v in sorted(d)))
            print(f"      worse than a second recording by more than 0.02 on {(d < FLOOR).sum()}, within 0.02 on {(abs(d) <= -FLOOR).sum()}, better on {(d > -FLOOR).sum()}")
            los = [interval(d, s)[0] for s in range(1, 21)]
            print(f"      lower end with 20 other seeds {min(los):+.4f} to {max(los):+.4f}, passes in {sum(round(v, 9) >= FLOOR for v in los)}")
            base = round(interval(d)[0], 9) >= FLOOR
            one = [(rows[i][0], interval(np.delete(d, i))[0]) for i in range(len(d))]
            turn = [(f, f"{lo:+.4f}") for f, lo in one if (round(lo, 9) >= FLOOR) != base]
            print(f"      one recording left out: lower end {min(v for _, v in one):+.4f} to {max(v for _, v in one):+.4f}, the verdict turns for {len(turn)} of {len(d)} {turn}")
            groups = [("A1 has five cells", [r[1] for r in rows if r[2] >= 5]), ("A1 and B1 have five", [r[1] for r in rows if min(r[2:]) >= 5])]
            if root == TEST:
                groups.append(("two-photon", [r[1] for r in rows if r[0].startswith(TWO_PHOTON)]))
            for what, keep in groups:
                print(f"      {what}: {verdict(np.array(keep)) if keep else 'no files'}")
