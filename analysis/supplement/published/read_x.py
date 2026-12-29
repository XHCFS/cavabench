"""the numbers of reading X from one ROOT of pipe.sh logs
ROOT/NAME.log is the log of recording NAME, NAME/ holds its analysis folders
prints 1 to 4 of the reading, and beside them the same numbers of the A1 run
A1 vs N20 shares of that run are the store column of look_corrected/m_N20.tsv
sizes are look_corrected/r_N20.tsv, overlap 0.5 is pairs/A from s2p_compare.py
pixel noise and tvar are the noise and fm lines of the logs
cell matching is s2p_compare.py, fixed-mask traces are fixed_mask.py
a crash on the store gives 0, a crash on X leaves the recording out and names it
bootstrap 10,000 resamples, seed 0, over recordings where the reference has a cell
usage: read_x.py ROOT"""
import os, re, subprocess, sys
import numpy as np

LOOK = "/home/lab/final-work/cavabench/results/look_corrected"
PL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plx")
NAN = float("nan")


def boot(v):
    v = np.asarray(v, float)
    v = v[v == v]
    if len(v) == 0:
        return NAN, NAN, NAN, 0
    rng = np.random.default_rng(0)
    m = np.median(v[rng.integers(0, len(v), (10000, len(v)))], axis=1)
    return float(np.median(v)), *map(float, np.percentile(m, [2.5, 97.5])), len(v)


def show(label, x, a):
    def one(t):
        m, lo, hi, n = t
        return "none" if n == 0 else f"{n} files median {m:.4f} [{lo:.4f}, {hi:.4f}]"
    print(label)
    print(f"  X  {one(boot(x))}")
    print(f"  A1 {one(boot(a))}")


def grab(pattern, text):
    m = re.search(pattern, text, re.M)
    return float(m.group(1)) if m else NAN


def ncell(folder):
    p = os.path.join(folder, "iscell.npy")
    if not os.path.exists(p):
        return None
    c = np.load(p)
    return int((c[:, 0] > 0).sum()) if c.size else 0


def compare(a_dir, b_dir):
    # frozen matcher, same line pipe.sh keeps
    r = subprocess.run([sys.executable, "-B", os.path.join(PL, "s2p_compare.py"), a_dir, b_dir],
                       capture_output=True, text=True)
    lines = [l for l in (r.stdout + r.stderr).splitlines() if l.startswith("cells")]
    return lines[0] if lines else ""


def parse_cells(line, a):
    pairs = grab(r"\bpairs=(\d+)", line)
    m08 = grab(r"\bmatched=(\S+)", line)
    new = grab(r"\bnew=(\S+)", line)
    corr = grab(r"corr median=(\S+)", line)
    return dict(n=a, m08=0.0 if m08 != m08 else m08, m05=(pairs / a) if pairs == pairs else 0.0,
                new=0.0 if new != new else new, corr=0.0 if corr != corr else corr)


def log_line(text, start):
    # N20 only, not N20.0 or N20.00 of the A1 run
    key = start.split()
    hits = [l for l in text.splitlines() if l.split()[:2] == key]
    return hits[0] if len(hits) == 1 else ""


def tool_read(text, crashed, tool, a_dir, b_dir):
    if (tool, "A1") in crashed:
        return "crash"
    a = ncell(a_dir)
    line = compare(a_dir, b_dir) if a_dir and os.path.isdir(a_dir) and os.path.isdir(b_dir) else ""
    if not line:
        line = log_line(text, tool + " N20")
        if a is None:
            a = grab(r"cells A=(\d+)", line)
            a = None if a != a else int(a)
    if a is None or a == 0:
        return None
    if (tool, "N20") in crashed:
        return dict(n=a, m08=0.0, m05=0.0, new=0.0, corr=0.0)
    if not line:
        sys.exit(f"no {tool} N20 line")
    return parse_cells(line, a)


def fm_read(text, crashed, a_dir):
    if ("s2p", "A1") in crashed:
        return "crash"
    a = ncell(a_dir)
    line = log_line(text, "fm N20")
    if a is None:
        n = grab(r"cells=(\d+)", line)
        a = None if n != n else int(n)
    if a is None or a == 0:
        return None
    if ("s2p", "N20") in crashed:
        return dict(fm=0.0, tvar=0.0, n=a)
    fm = grab(r"bin4 median=(\S+)", line)
    tvar = grab(r"tvar=(\S+)", line)
    if fm != fm:
        sys.exit("no fm N20 line")
    return dict(fm=fm, tvar=tvar, n=a)


def read_log(path):
    text = open(path, errors="replace").read()
    crashed = {tuple(l.split()[1:]) for l in text.splitlines() if l.split()[:1] == ["crash"]}
    return text, crashed, grab(r"^ratio N20 (\S+)", text), grab(r"^noise N20 .*pix_sd_ratio_median=(\S+)", text)


def a1_table():
    rows = [l.split("\t") for l in open(LOOK + "/m_N20.tsv") if l.strip() and not l.startswith("file")]
    store = {}
    for f, tool, metric, s, *_ in rows:
        store.setdefault(f, {})[tool, metric] = float(s)
    sizes = {l.split("\t")[0]: float(l.split("\t")[1]) for l in open(LOOK + "/r_N20.tsv") if l.strip() and not l.startswith("file")}
    return store, sizes


def load_run(log_path, folder):
    text, crashed, size, noise = read_log(log_path)
    rec = {"size": size, "noise": noise, "crash": crashed, "done": "PIPE_DONE" in text}
    rec["s2p"] = tool_read(text, crashed, "s2p", os.path.join(folder, "sA1"), os.path.join(folder, "sN20"))
    rec["cm"] = tool_read(text, crashed, "cm", os.path.join(folder, "cA1"), os.path.join(folder, "cN20"))
    rec["fm"] = fm_read(text, crashed, os.path.join(folder, "sA1"))
    return rec


def names_of(root):
    return sorted(n for n in os.listdir(root) if os.path.isdir(os.path.join(root, n)) and not n.startswith("."))


def series(got, key, field):
    out = []
    for rec in got.values():
        v = rec[key]
        if v in (None, "crash") or not rec["done"]:
            continue
        out.append(v[field])
    return out


def a1_vals(names, store, logs, tool, field, metric=None):
    out = []
    for n in names:
        rec = logs.get(n)
        if not rec:
            continue
        v = rec[tool]
        if v in (None, "crash"):
            continue
        if metric and n in store and (tool, metric) in store[n] and store[n][tool, metric] == store[n][tool, metric]:
            out.append(store[n][tool, metric])
        else:
            out.append(v[field])
    return out


def main(root):
    names = names_of(root)
    got, left, unfinished = {}, [], []
    for n in names:
        log = os.path.join(root, n + ".log")
        if not os.path.exists(log):
            sys.exit(f"{n}: no {n}.log")
        rec = load_run(log, os.path.join(root, n))
        if not rec["done"]:
            unfinished.append(n)
            continue
        got[n] = rec
        for tool in "s2p", "cm":
            if rec[tool] == "crash":
                left.append(f"{n} {tool}")
    store, sizes = a1_table()
    a1_names = sorted(store)
    logs = {n: load_run(f"{LOOK}/logs/{n}.log", f"{LOOK}/logs/{n}") for n in a1_names}
    print(f"X recordings {len(got)} of {len(names)}")
    if unfinished:
        print("left out, no PIPE_DONE:", ", ".join(unfinished))
    if left:
        print("left out, crash on X:", ", ".join(left))
    crashed_store = [n for n, rec in got.items() for t in ("s2p", "cm") if (t, "N20") in rec["crash"]]
    if crashed_store:
        print("store crash, counted as 0:", ", ".join(sorted(set(crashed_store))))
    print("1 size, times smaller than raw")
    show("  size", [got[n]["size"] for n in got], [sizes[n] for n in a1_names])
    same = [n for n in got if n in sizes]
    if same:
        show("  size, same names as X", [got[n]["size"] for n in same], [sizes[n] for n in same])
    print("2 share of accepted cells found again, and new cells")
    for tool in "s2p", "cm":
        show(f"  {tool} overlap 0.8", series(got, tool, "m08"), a1_vals(a1_names, store, logs, tool, "m08", "matched"))
        show(f"  {tool} overlap 0.5", series(got, tool, "m05"), a1_vals(a1_names, store, logs, tool, "m05"))
        show(f"  {tool} new", series(got, tool, "new"), a1_vals(a1_names, store, logs, tool, "new", "new"))
        if same:
            show(f"  {tool} overlap 0.8, same names as X",
                 series({n: got[n] for n in same}, tool, "m08"),
                 a1_vals(same, store, logs, tool, "m08", "matched"))
    print("3 correlation of matched traces, and of fixed-mask traces over 4 frames")
    for tool in "s2p", "cm":
        show(f"  {tool} corr", series(got, tool, "corr"), a1_vals(a1_names, store, logs, tool, "corr", "corr"))
    show("  fm bin4", series(got, "fm", "fm"), a1_vals(a1_names, store, logs, "fm", "fm", "fm"))
    print("4 pixel noise of the store over X, and variance of cell traces over X")
    show("  pix_sd", [got[n]["noise"] for n in got], [logs[n]["noise"] for n in a1_names])
    show("  tvar", series(got, "fm", "tvar"), a1_vals(a1_names, store, logs, "fm", "tvar"))
    print("A1 run: look_corrected m_N20.tsv r_N20.tsv and logs, all 40 unless marked same names")


if __name__ == "__main__":
    assert len(sys.argv) == 2, __doc__
    main(sys.argv[1])
