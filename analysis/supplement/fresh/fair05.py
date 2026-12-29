"""the fair rule with cells matched at an overlap of 0.5, by the rule in JOURNAL.md, cycle 115
the counts at 0.5 are written into a copy of the logs in place of those at 0.8, the frozen programs then give the verdict
with ROOT and NAMES it reads another set at 20 times, whose m_20.tsv the reader at 0.8 has written before
usage: fair05.py [ROOT NAMES]"""
import os, re, subprocess, sys, tempfile
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, "/home/lab/tmp/e110/read")
from read_bl2 import NAMES, P, boot, table
from gate3b import FLOOR

V = "/home/lab/tmp/e112/v/root"
SETS = (("test half", "/home/lab/tmp/e110/n/root", NAMES, {"20": "our store, 20 times", "10": "our store, 10 times", "2": "Anscombe codec", "3": "steps of half the noise", "20.00": "x265 on the values", "20.0": "x265 on the transform"}),
        ("validation half", V, V + "/val.txt", {"20": "our store, 20 times", "40": "40 times", "80": "80 times"}))


def at_half(m):
    # a line without pairs has none at 0.5 either
    a, b, k = int(m[2]), int(m[3]), int((re.search(r"pairs=(\d+)", m[0]) or [0, 0])[1])
    return re.sub(r"matched=\S+ new=\S+", f"matched={k / a} new={(b - k) / a}", m[0])


def verdict(root, names, logs, r, change):
    with tempfile.TemporaryDirectory() as d:
        for n in names:
            os.symlink(os.path.realpath(f"{root}/{n}"), f"{d}/{n}")
            s = re.sub(r"^(?:s2p|cm) (\S+) cells A=(\d+) B=(\d+) .*$", at_half, logs[n], flags=re.M) if change else logs[n]
            # a store smaller than its number is read as the exact movie, so 2 and 3 get a number below any size
            open(f"{d}/{n}.log", "w").write(re.sub(r"^((?:ratio|s2p|cm|fm|noise|truth|crash \w+) N)([23])(?=\s)", r"\g<1>1.\2", s, flags=re.M))
        open(d + "/names", "w").write("\n".join(names))
        w = "N1." + r if r in "23" else "N" + r
        subprocess.run([sys.executable, "-B", P + "/metrics_tsv.py", d, d + "/names", d + "/m", d + "/r", w], check=True, stdout=subprocess.DEVNULL)
        assert all(l.split("\t")[2] == w for l in open(d + "/r").read().splitlines()[1:]), "read as the exact movie"
        return open(d + "/m").read(), table(d + "/m")


if len(sys.argv) == 3:
    SETS = ((sys.argv[1], *sys.argv[1:], {"20": "our store, 20 times"}),)
for what, root, lst, stores in SETS:
    names = open(lst).read().split()
    logs = {n: open(f"{root}/{n}.log").read() for n in names}
    for r, store in stores.items():
        same, strict = verdict(root, names, logs, r, False)
        # the known tables come out when nothing is changed
        assert sorted(same.splitlines()) == sorted(open(f"{root}/m_{r}.tsv").read().splitlines()), (what, r)
        _, half = verdict(root, names, logs, r, True)
        print(f"\n{what}, {len(names)} recordings, {store}")
        for key, rows in half.items():
            a, b = (np.array([t[key][n] for n in names]) for t in (strict, half))
            if key[1] not in ("matched", "new"):
                assert np.array_equal(a, b, equal_nan=True), key
                continue
            line = f"  {key[0]:3s} {key[1]:7s}"
            for lim, x in ("0.8", a), ("0.5", b):
                m, lo, hi = boot(x[~np.isnan(x)])
                line += f" | {lim}: {(~np.isnan(x)).sum():2d} {m:+.3f} [{lo:+.3f}, {hi:+.3f}] {'holds' if lo >= FLOOR[key[1]] else 'UNDER'}"
            print(line)
