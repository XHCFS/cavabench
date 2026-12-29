"""the numbers of cycle 119 in the journal paper, counted a second time from the logs
rules: JOURNAL.md, cycle 114 (03:30), cycle 117 (09:02) and cycle 118 (09:23), written before read_real.py, read_jxl.py and read_draws.py were opened
usage: c119.py > c119.log"""
import csv
import pathlib
import re
import sys
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.dont_write_bytecode = True
from gate3b import FLOOR, boot, gap
from null import passes

W = pathlib.Path(__file__).resolve().parents[2]
T = W / "results/supplement"
REAL, NEW, OLD = f"{T}/detectors", f"{T}/draws", f"{T}/../choice_corrected/logs"
KEYS = [("s2p", m) for m in ("matched", "new", "corr", "f1")] + [("fm", "fm")] + [("cm", m) for m in ("matched", "new", "corr", "f1")]
NAN = float("nan")


def nine(path, movie, at=.8, store=False):
    # the nine measures of one movie, a store has 0 where the original has cells and the measure is undefined
    log, out = open(path).read(), []
    for tool in ("s2p", "fm", "cm"):
        line, = re.findall(rf"^{tool} {re.escape(movie)}(?: (.*))?$", log, re.M)
        w = dict(re.findall(r"(\w+)=(\S+)", line.replace("corr median", "corr").replace("event_f1 median", "f1")))
        if tool == "fm":
            v = [float(re.search(r"bin4 median=(\S+)", line)[1]) if w else NAN]
        elif not w:
            v = [NAN] * 4
        else:
            a, b = int(w["A"]), int(w["B"])
            again = round(float(w["matched"]) * a) if at == .8 else int(w.get("pairs", 0))
            assert at != .8 or abs(float(w["new"]) - (b - again) / a) < 6e-5, (path, movie)
            v = [again / a, (b - again) / a, float(w.get("corr", NAN)), float(w.get("f1", NAN))]
            if store:
                v = [0. if x != x else x for x in v]
        out += v
    return out


def judge(title, rows):
    # rows of (first, seconds), one for each recording, nine values each
    print(title)
    good, out = [], {}
    for j, (tool, m) in enumerate(KEYS):
        d = np.array([gap(m, first[j], *(s[j] for s in seconds)) for first, seconds in rows])
        d = d[d == d]
        med, lo, hi = boot(d)
        # another random stream, to see how much the ends depend on it
        r = np.random.default_rng(119)
        lo2, hi2 = np.percentile(np.median(d[r.integers(0, len(d), (100000, len(d)))], axis=1), [2.5, 97.5])
        good.append(lo >= FLOOR[m])
        out[tool, m] = len(d), med, lo, hi, good[-1]
        print(f"  {tool:3} {m:7} {len(d):2} files {med:+.4f} [{lo:+.4f}, {hi:+.4f}] other draws [{lo2:+.4f}, {hi2:+.4f}] median {'over' if med >= FLOOR[m] else 'UNDER'} low end {'over' if good[-1] else 'UNDER'}  each {np.sort(d).round(3).tolist() if len(d) < 8 else ''}")
    print(f"  low end over the limit in {sum(good)} of 9")
    return out


def real():
    logs = sorted(pathlib.Path(REAL).glob("z*.log"))
    assert len(logs) == 7 and all("PIPE_DONE" in p.read_text() for p in logs)
    # the mean of both draws, simulated less real
    pairs = [[nine(p, m) for m in ("A2", "B2", "RA", "RB")] for p in logs]
    undefined = np.isnan(np.array(pairs)).sum()
    print("undefined values", undefined)
    assert not undefined
    simulated = judge("\n== simulated less real second recording", [(np.mean(x[:2], axis=0), x[2:]) for x in pairs])
    store = judge("\n== store at 20 times less real", [(nine(p, "N20", store=True), x[2:]) for p, x in zip(logs, pairs)])
    judge("\n== store at 20 times less simulated", [(nine(p, "N20", store=True), x[:2]) for p, x in zip(logs, pairs)])
    facts = {}
    for name, rx in (("size", r"counted size (\S+)"), ("means correlate", r"means correlate (\S+)"), ("noise of the paths", r"paths correlates (\S+)"), ("drawn", r"drawn (\S+)"), ("variance over twice L's", r"twice L's (\S+)")):
        v = [float(x) for p in logs for x in re.findall(rx, p.read_text())]
        facts[name] = min(v), max(v)
        print(f"  {name}: {len(v)} values, {min(v)} to {max(v)}, median {np.median(v):.4f}")
    return simulated, store, facts


def draws():
    names = sorted(p.stem for p in pathlib.Path(NEW).glob("d*.log"))
    assert len(names) == 19 and names == sorted(open(f"{T}/../choice_corrected/val.txt").read().split())
    logs = lambda root: [open(f"{root}/{n}.log").read() for n in names]
    assert all("PIPE_DONE" in x and set(re.findall(r"seed=(-?\d+)", x)) == {"13", "-13", "14", "-14"} for x in logs(NEW))
    assert all(set(re.findall(r"seed=(-?\d+)", x)) == {"11", "-11", "12", "-12"} for x in logs(OLD))
    sizes = [float(re.search(r"counted size (\S+)", x)[1]) for x in logs(NEW)]
    print(f"\n== two new draws, 19 recordings, size median {np.median(sizes):.3f}, {min(sizes):.3f} to {max(sizes):.3f}")
    out = {}
    for at in (.8, .5):
        new, old = (np.array([[nine(f"{root}/{n}.log", m, at) for m in ("A2", "B2")] for n in names]) for root in (NEW, OLD))
        store = [nine(f"{NEW}/{n}.log", "N20", at, True) for n in names]
        out[at] = judge(f"\n-- store from seed 13 less the mean of the new pairs, overlap {at}", list(zip(store, new)))
        keep = [i for i, n in enumerate(names) if n != "d001861_ACC10_k1"]
        judge(f"\n-- the same without d001861_ACC10_k1, overlap {at}", [(store[i], new[i]) for i in keep])
        for title, stand, against in (("new for the store, against the old", new, old), ("old for the store, against the new", old, new)):
            for way in ("as a store", "left out"):
                rng, held = np.random.default_rng(1190), np.zeros((2000, 9), bool)
                for i in range(2000):
                    coin = rng.integers(0, 2, (19, 2))
                    # the fixed masks use the cells of Suite2p and share its coin
                    pick = np.repeat(coin, (5, 4), axis=1)
                    x = np.take_along_axis(stand, pick[:, None], 1)[:, 0]
                    if way == "as a store":
                        cells = np.repeat(~np.isnan(x[:, [0, 5]]), (5, 4), axis=1)
                        x[np.isnan(x) & cells] = 0
                    for j, (_, m) in enumerate(KEYS):
                        a, b = against[:, 0, j], against[:, 1, j]
                        mean = np.where(np.isnan(a), b, np.where(np.isnan(b), a, (a + b) / 2))
                        held[i, j] = passes((x[:, j] - mean) * (-1 if m == "new" else 1), FLOOR[m])
                out[at, title, way] = held.all(1).sum()
                print(f"  overlap {at}, {title}, undefined {way}: all nine {held.all(1).sum()} of 2000, each {held.mean(0).round(3).tolist()}")
    return out


def jxl():
    rows, bench, ours, raw = {}, {}, {}, {}
    for l in open(f"{T}/speed/rows.txt"):
        if l.startswith("ROW"):
            _, name, version, effort, part, frames, pixels, size, cpu, good = l.split()
            assert good == "exact" and (name, version, effort, part) not in rows
            rows[name, version, effort, part] = int(pixels), int(size), float(cpu)
    for w in "01":
        for l in open(f"{T}/speed/w{w}.txt"):
            if "|" in l:
                name, r, stored, same, _ = l.split(maxsplit=4)
                assert same == "True"
                raw[name], ours[name] = int(r), int(stored)
    for r in csv.DictReader(open(f"{W}/results/baselines.csv")):
        if r["codec"] == "jxl" and pathlib.Path(r["file"]).stem in ours:
            assert r["roundtrip_ok"] == "True"
            name = pathlib.Path(r["file"]).stem
            bench[name] = raw[name] / float(r["ratio"])
    assert len(ours) == len(bench) == 40
    whole = {e: {n: rows[n, "0.13.0", e, "whole"][1] for n in ours} for e in ("7", "9")}
    whole["10"] = {n: bench[n] * rows[n, "0.13.0", "10", "4"][1] / rows[n, "0.11.1", "7", "4"][1] for n in ours}
    assert all(rows[n, "0.13.0", "10", "4"][0] == rows[n, "0.11.1", "7", "4"][0] <= 4e6 for n in ours)
    whole["bench"] = bench
    whole["best"] = {n: min(whole[e][n] for e in ("7", "9", "10")) for n in ours}
    print("\n== JPEG XL 0.13 over ours, test half")
    ratio, pace = {}, {}
    for e, sizes in whole.items():
        v = np.array([sizes[n] / ours[n] for n in ours])
        ratio[e] = np.median(v), (v > 1).sum()
        print(f"  effort {e:5} median {np.median(v):.4f} [{boot(v)[1]:.4f}, {boot(v)[2]:.4f}] ours smaller on {(v > 1).sum()} of 40")
    for e, part in (("7", "whole"), ("9", "whole"), ("10", "4")):
        x = [rows[n, "0.13.0", e, part] for n in ours]
        pace[e] = sum(a[0] for a in x) / sum(a[2] for a in x) / 1e6
        print(f"  effort {e}: {pace[e]:.4f} million pixels a second of processor time")
    return ratio, pace


if __name__ == "__main__":
    real()
    jxl()
    draws()
