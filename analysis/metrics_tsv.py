"""the two inputs of gate3b.py from the logs of pipe.sh
ROOT/<file>.log gives `ratio N20 x` and `ratio exact x`
and the s2p, cm and fm lines of N20 and of A2 against A1, and of B2 against B1
a recording is read at N20 when that is at least 20 times smaller and as exact otherwise, its scores play no part in that
s2p and cm lines are s2p_compare.py lines, fm is the first bin4 median of a fixed_mask.py line
a tool's metrics are nan for a line whose reference (A1, or B1 for B2) has no accepted cell
corr and f1 of a second recording are nan when no two cells overlap by half
an undefined value of the store counts as 0 where its reference has an accepted cell
the last column of the ratios says inside when no defined metric is worse than the worse of the two pairs by more than gate3b's floor
exact is the stored movie itself, so it matches everything
a tool that crashed on A1, A2, B1 or B2 says nothing about that file, so all its metrics are nan, and those of fm go with s2p on A1 or B1
one that crashed on the store alone gives it the worst values, 0 and for new one more than the worse second recording has
a missing line is an error
usage: metrics_tsv.py ROOT FILES.txt OUT_METRICS.tsv OUT_RATIOS.tsv [N20]"""
import os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gate3b import FLOOR, gap

NAN = float("nan")
KEYS = [(t, k) for t in ("s2p", "cm") for k in ("matched", "new", "corr", "f1")] + [("fm", "fm")]


def num(pattern, text, path):
    m = re.search(pattern + r"(\S+)", text)
    if not m:
        sys.exit(f"{path}: no {pattern} in `{text}`")
    return float(m.group(1))


def values(root, f, lines, name, path, crashed):
    # {(tool, metric): value} of one rung or second recording
    ref, out = "B1" if name == "B2" else "A1", dict.fromkeys(KEYS, NAN)
    for tool in ("s2p", "cm", "fm"):
        hits = [l.split(None, 2)[2:] for l in lines if l.split()[:2] == [tool, name]]
        if len(hits) != 1:
            sys.exit(f"{path}: {len(hits)} lines `{tool} {name}`, need 1")
        if ("s2p", ref) in crashed if tool == "fm" else any((tool, n) in crashed for n in ("A1", "A2", "B1", "B2")):
            continue
        cells = np.load(f"{root}/{f}/{'c' if tool == 'cm' else 's'}{ref}/iscell.npy")[:, 0] > 0
        if not cells.any():
            continue
        if (tool, name) in crashed:
            out.update({(tool, k): float(k == "new") for k in ("matched", "new", "corr", "f1")})
            continue
        text = hits[0][0] if hits[0] else ""
        if tool == "fm":
            out["fm", "fm"] = num(r"bin4 median=", text, path)
        else:
            out[tool, "matched"], out[tool, "new"] = num(r"\bmatched=", text, path), num(r"\bnew=", text, path)
        if "event_f1 median=" in text:
            out[tool, "corr"], out[tool, "f1"] = num(r"corr median=", text, path), num(r"event_f1 median=", text, path)
        if name not in ("A2", "B2"):
            out.update({k: 0.0 for k in KEYS if k[0] == tool and out[k] != out[k]})
    return out


def short(metric, store, *pairs):
    # further from the original than every second recording
    g = [x for x in (gap(metric, store, p) for p in pairs) if x == x]
    return bool(g) and max(g) < FLOOR[metric]


if __name__ == "__main__":
    assert len(sys.argv) in (5, 6), __doc__
    root, files, out_m, out_r, want = *sys.argv[1:], *["N20"][len(sys.argv) - 5:]
    rows, ratios = [], []
    for f in open(files).read().split():
        path = f"{root}/{f}.log"
        lines = [l for l in open(path).read().splitlines() if l.strip()]
        sizes = dict(l.split()[1:] for l in lines if l.split()[0] == "ratio")
        crashed = {tuple(l.split()[1:]) for l in lines if l.split()[0] == "crash"}
        for tool, n in sorted(crashed):
            print(f"{f}: {tool} crashed on {n}")
        if "exact" not in sizes:
            sys.exit(f"{path}: no line `ratio exact`")
        if want not in sizes:
            sys.exit(f"{path}: no line `ratio {want}`")
        rung = want if float(sizes[want]) >= float(want[1:]) else "exact"
        a, b = (values(root, f, lines, n, path, crashed) for n in ("A2", "B2"))
        if rung == "exact":
            # nan stays nan where A1 has no cell
            v = {k: x if x != x else float(k[1] != "new") for k, x in a.items()}
            v.update({(t, k): 1.0 for t, k in KEYS if k in ("corr", "f1") and v[t, "matched"] == 1})
        else:
            v = values(root, f, lines, rung, path, crashed)
            v.update({(t, "new"): 1 + max([x for x in (a[t, "new"], b[t, "new"]) if x == x], default=0) for t, n in crashed if n == rung and v[t, "new"] == v[t, "new"]})
        inside = not any(short(k[1], v[k], a[k], b[k]) for k in KEYS)
        rows += [[f, *k, v[k], a[k], b[k]] for k in KEYS]
        ratios.append([f, float(sizes[rung]), rung, "inside" if inside else "outside"])
    with open(out_m, "w") as fh:
        fh.write("file\ttool\tmetric\tstore\ta\tb\n")
        fh.writelines("\t".join(map(str, r)) + "\n" for r in rows)
    with open(out_r, "w") as fh:
        fh.write("file\tratio\trung\tcheck\n")
        fh.writelines("\t".join(map(str, r)) + "\n" for r in ratios)
