"""the codecs of today under the fair rule on the test half, second run, by the rule in JOURNAL.md c110, 12:18
2 = the Anscombe codec with the gain fitted to A1, 3 = every pixel in steps of half its own noise
20 = x265 on the values, 20.0 = x265 on the Anscombe transform
ROOT holds NAME.log beside NAME/, with the cell lists and N*.txt, for the 40 recordings
ends before any analysis is read when a store is not what the rule says
usage: read_bl2.py ROOT"""
import os, re, subprocess, sys, tempfile
import numpy as np
sys.path.insert(0, "/home/lab/tmp/e109/bl_read")
from read_bl import LOOK, NAMES, P, boot, nine, size, table

STORES = {"2": "the Anscombe codec with the fitted gain", "3": "every pixel in steps of half its noise",
          "20": "x265 on the values", "20.0": "x265 on the Anscombe transform"}


def number(what, text):
    return float(re.search(rf"^{what} (\S+)", text, re.M).group(1))


def stores_ok(txt, names, video=("20", "20.0")):
    # the stores themselves, nothing of any analysis
    ok = True
    step = {r: np.array([number("step in noise sd", txt[n, r]) for n in names]) for r in "23"}
    for r, s in step.items():
        print(f"steps of {r} in noise sd: median {np.median(s):.3f}, range {s.min():.3f} to {s.max():.3f}, above 0.55 on {(s > .55).sum()}, above 0.75 on {(s > .75).sum()}")
    print("  " + " ".join(f"{s:.2f}" for s in step["2"]))
    for n, s in zip(names, step["3"]):
        if not .48 <= s <= .52:
            ok = False
            print(f"  {n}: the step of 3 is {s:.3f}")
    print("gain not positive, 2 is then 3:", [n for n in names if number("gain", txt[n, "2"]) <= 0])
    for r in video:
        x = np.array([number("the counted size", txt[n, r]) for n in names])
        print(f"size of {r}: {x.min():.2f} to {x.max():.2f}")
        for n, v in zip(names, x):
            if 20 <= v <= 20.5:
                continue
            tries = sorted((float(c), float(q)) for c, q in re.findall(r"^crf (\S+) ratio (\S+)", txt[n, r], re.M))
            best = min(c for c, q in tries if q >= 20)
            under = [c for c, q in tries if q < 20]
            why = "even its best quality is smaller" if not under else "its next finer quality is above the limit" if best - max(under) < .015 else None
            ok &= why is not None
            print(f"  {n}: {v:.2f}x, {why or 'NOT EXPLAINED'} {tries[:3] if not under else [t for t in tries if abs(t[0] - best) < .02]}")
    return ok


def main(root):
    names = open(NAMES).read().split()
    assert len(names) == 40
    logs = {n: open(f"{root}/{n}.log").read() for n in names}
    a1 = lambda s: re.search(r"^([0-9a-f]{64})  A1\.npy$", s, re.M).group(1)
    other = [n for n in names if a1(logs[n]) != a1(open(f"{LOOK}/{n}.log").read())]
    if other:
        sys.exit(f"A1 is not that of the look: {other}")
    txt = {(n, r): open(f"{root}/{n}/N{r}.txt").read() for n in names for r in STORES}
    if not stores_ok(txt, names):
        sys.exit("a store is not what the rule says, nothing is read")
    fly = [n for n in names if n.startswith("d000727")]
    assert len(fly) == 9
    rest, held = [n for n in names if n not in fly], {}
    ours = table(LOOK + "/m_N20.tsv")
    print("\nour store at 20 times, without the nine fly recordings")
    held["ours", "rest"] = nine(ours, rest)
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(__file__))) as d:
        # metrics_tsv.py reads a store smaller than its number as the exact movie, so 2 and 3 get a number below any size
        for n in names:
            os.symlink(os.path.realpath(f"{root}/{n}"), f"{d}/{n}")
            open(f"{d}/{n}.log", "w").write(re.sub(r"^((?:ratio|s2p|cm|fm|noise|truth|crash \w+) N)([23])(?=\s)", r"\g<1>1.\2", logs[n], flags=re.M))
        for r, what in STORES.items():
            w = "N1." + r if r in "23" else "N" + r
            subprocess.run([sys.executable, "-B", P + "/metrics_tsv.py", d, NAMES, f"{root}/m_{r}.tsv", f"{root}/r_{r}.tsv", w], check=True)
            rows = [l.split("\t") for l in open(f"{root}/r_{r}.tsv").read().splitlines()[1:]]
            assert all(x[2] == w for x in rows), "a store was read as the exact movie"
            g, s = table(f"{root}/m_{r}.tsv"), np.array([float(x[1]) for x in rows])
            print(f"\n{what} ({r}), all 40")
            held[r, "all"] = nine(g, names)
            if r in "23":
                size("size of atlab's coder", s)
                size("size of dj-photon-codecs' coder", np.array([number("blosc size", txt[n, r]) for n in names]))
            else:
                size("size", s)
                print("  all ten conditions", "PASS" if held[r, "all"] == 9 and np.median(s) >= 20 else "FAIL")
            print(f"{what} ({r}), without the nine fly recordings")
            held[r, "rest"] = nine(g, rest)
            for who, part in ("all 40", names), ("without the nine", rest):
                print(f"  our store at 20 times less this one, paired, {who}, decides nothing")
                for (t, k), x in g.items():
                    x = np.array([ours[t, k][n] - x[n] for n in part]); x = x[~np.isnan(x)]
                    print("  %3s %-8s %2d files %+.4f [%+.4f, %+.4f]" % (t, k, len(x), *boot(x)))
    return held


if __name__ == "__main__":
    main(sys.argv[1])
