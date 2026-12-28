"""verdict of the one look at the test half, by the rule in JOURNAL c102, "TX-V step 3"
the sizes are read in the order given, each with gate3b.py on all files and on the lossy ones alone, and both must pass
the first size that fails ends the sequence, the ones behind it are not read
Gate 3b is the first size, the larger ones never change it
beside each size and deciding nothing: two-photon and camera voltage alone, and the median d of every lab
ROOT/rerun.txt names the files that ran a second time after a crash
usage: look.py ROOT FILES.txt N20 [N40 [N80]]"""
import os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gate3b import gap

GROUPS = {"two-photon": ("d000168", "d000454", "d000727", "sub-"), "camera voltage": ("z8176722",)}


def lab(name):
    # the ten files of d001565 are named after their animals
    return "d001565" if name.startswith("sub-") else name.split("_")[0]


def gate(title, rows, sizes, size):
    # gate3b.py on part of the tables, True when it passes
    if not sizes:
        print(f"\n{title}: no files")
        return False
    names = {r[0] for r in sizes}
    for path, lines in ((M + ".part", [r for r in rows if r[0] in names]), (R + ".part", sizes)):
        open(path, "w").writelines("\t".join(l) + "\n" for l in lines)
    out = subprocess.run([sys.executable, HERE + "/gate3b.py", M + ".part", R + ".part", size], capture_output=True, text=True, check=True).stdout
    print(f"\n{title}\n{out}", end="")
    return out.rstrip().endswith("GATE3B PASS")


assert len(sys.argv) > 3, __doc__
root, files, *rungs = sys.argv[1:]
assert [float(g[1:]) for g in rungs] == sorted(float(g[1:]) for g in rungs), "sizes go from small to large"
# a crash on a recording or its second one is read only after a second run
twice = open(f"{root}/rerun.txt").read().split() if os.path.exists(f"{root}/rerun.txt") else []
again = [f for f in open(files).read().split() if f not in twice and any(l.split()[:1] == ["crash"] and l.split()[2] in ("A1", "A2", "B1", "B2") for l in open(f"{root}/{f}.log"))]
if again:
    sys.exit(f"crashed on a recording, run once more and then named in {root}/rerun.txt: {' '.join(again)}")
for i, g in enumerate(rungs):
    M, R = f"{root}/m_{g}.tsv", f"{root}/r_{g}.tsv"
    subprocess.run([sys.executable, HERE + "/metrics_tsv.py", root, files, M, R, g], check=True)
    rows, sizes = ([l.split("\t") for l in open(p).read().splitlines()[1:]] for p in (M, R))
    lossy = [r for r in sizes if r[2] != "exact"]
    ok = gate(f"{g} on all {len(sizes)} files, {len(sizes) - len(lossy)} of them exact", rows, sizes, g[1:])
    ok &= gate(f"{g} on the {len(lossy)} lossy files", rows, lossy, g[1:])
    for name, labs in GROUPS.items():
        gate(f"beside it, {name}", rows, [r for r in sizes if r[0].startswith(labs)], g[1:])
    print("\nbeside it, median d of every lab")
    for one in sorted({lab(r[0]) for r in sizes}):
        d = {}
        for f, tool, metric, *x in rows:
            if lab(f) == one:
                d.setdefault(f"{tool} {metric}", []).append(gap(metric, *map(float, x)))
        print(f"{one} files {sum(lab(r[0]) == one for r in sizes)} ", " ".join(f"{k} {np.nanmedian(v):+.3f}" if not np.isnan(v).all() else f"{k} none" for k, v in d.items()))
    print(f"\nVERDICT {g}{' (GATE 3b)' if i == 0 else ''}: {'PASS' if ok else 'FAIL'}")
    if not ok:
        break
