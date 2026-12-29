"""the prospective reading of the frozen store on the fresh recordings, by the rule in JOURNAL.md c113, 03:13, and c114
ends before any closeness is read when a run is missing or a size is not what the rule says
usage: read_fresh.py ROOT TABLE [STORE]   ROOT holds NAME.log beside NAME/, TABLE is fresh.tsv, STORE is 20 when not given"""
import csv, re, subprocess, sys
import numpy as np
sys.dont_write_bytecode = True
sys.path[:0] = ["/home/lab/tmp/e111/read", "/home/lab/tmp/e109/bl_read"]
# read_bl brings the folder of the frozen gate3b.py
from read_bl import P, boot, nine, table
from gate3b import FLOOR
from read_n import shared


def cells(log, tool):
    # cells the program itself accepts in A1
    m = re.search(rf"^{tool} A2 cells A=(\d+)", log, re.M)
    return int(m[1]) if m else 0


def many(t, names, logs, least=10):
    # a program's measures where it accepts that many cells, the fixed masks are those of Suite2p
    held = 0
    for (p, k), rows in t.items():
        some = [n for n in names if cells(logs[n], "s2p" if p == "fm" else p) >= least]
        x = np.array([rows[n] for n in some])
        x = x[~np.isnan(x)]
        m, lo, hi = boot(x) if len(x) else (np.nan,) * 3
        held += lo >= FLOOR[k]
        print(f"  {p:3s} {k:8s} {len(x):2d} files {m:+.3f} [{lo:+.3f}, {hi:+.3f}]", "" if lo >= FLOOR[k] else "UNDER")
    print("  measures that hold:", held, "of 9")


if __name__ == "__main__":
    root, tab, r = sys.argv[1], sys.argv[2], (sys.argv[3:] or ["20"])[0]
    rows = list(csv.DictReader(open(tab), delimiter="\t"))
    kind = {x["name"] + "_cut" * (x["used"] != x["frames"]): x["modality"] for x in rows}
    names = sorted(kind)
    logs = {n: open(f"{root}/{n}.log").read() for n in names}
    bad = [n for n in names if "PIPE_DONE" not in logs[n]]
    print(len(names), "recordings, crashes:", [(n, l) for n in names for l in re.findall(r"^crash .*$", logs[n], re.M)] or "none")
    if bad:
        sys.exit(f"not complete, nothing is read: {bad}")
    h = {n: shared(logs[n]) for n in names}
    low = {n: min(h[n]["A1 A2", 8], h[n]["B1 B2", 8]) for n in names}
    print(f"noise two halves share over 8 pixels, lower of both pairs: median {np.median(list(low.values())):+.3f}, below -0.10:", {n: v for n, v in low.items() if v < -.1} or "none")
    size = np.array([float(re.search(rf"^ratio N{r} (\S+)", logs[n], re.M)[1]) for n in names])
    print(f"sizes {size.min():.2f} to {size.max():.2f}, median {np.median(size):.2f}, under 20:", [n for n, s in zip(names, size) if s < 20] or "none")
    open(f"{root}/names.txt", "w").write("\n".join(names) + "\n")
    subprocess.run([sys.executable, "-B", P + "/metrics_tsv.py", root, f"{root}/names.txt", f"{root}/m_{r}.tsv", f"{root}/r_{r}.tsv", "N" + r], check=True)
    exact = [l.split("\t")[0] for l in open(f"{root}/r_{r}.tsv").read().splitlines()[1:] if l.split("\t")[2] != "N" + r]
    # a file larger than its number cannot pass as the exact movie
    if exact:
        sys.exit(f"read as the exact movie: {exact}")
    t = table(f"{root}/m_{r}.tsv")
    print(f"\nTHE VERDICT, all {len(names)}")
    held = nine(t, names)
    print("  all ten conditions", "PASS" if held == 9 and np.median(size) >= 20 else "FAIL")
    for what, ok in (("two-photon calcium", lambda m: m == "two-photon calcium"), ("camera", lambda m: "camera" in m)):
        some = [n for n in names if ok(kind[n])]
        print(f"\nbeside it, {what} alone, {len(some)}")
        nine(t, some)
    print("\nbeside it, where the program accepts at least ten cells")
    many(t, names, logs)
