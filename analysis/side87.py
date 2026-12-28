"""the two per-file readings reported beside the Gate 3b verdict, from the same tables as gate3b.py
strict: Gate 3 against A1 on every defined s2p and cm metric (matched >= 0.98, new <= 0.02, corr >= 0.99, f1 >= 0.97) and the noise line of the stored rung in ROOT/<file>.log (gain and pixel sd within 5%), which exact passes
single draw: every defined metric of the store no worse than the worse of the two pairs
a nan metric is left out of both readings and counted
a file with no defined s2p or cm metric is undefined for both, never a pass
usage: side87.py METRICS.tsv RATIOS.tsv ROOT"""
import re, sys
import numpy as np

STRICT = {"matched": lambda x: x >= 0.98, "new": lambda x: x <= 0.02, "corr": lambda x: x >= 0.99, "f1": lambda x: x >= 0.97}
assert len(sys.argv) == 4, __doc__
rows = [l.split() for l in open(sys.argv[1]) if l.strip() and not l.startswith("file")]
files = sorted({r[0] for r in rows})
rung = {l.split()[0]: l.split()[2] for l in open(sys.argv[2]) if l.strip() and not l.startswith("file")}
ns = nd = 0
for f in files:
    strict, inside, left, used = True, True, 0, 0
    for _, tool, metric, *v in (r for r in rows if r[0] == f):
        s, *p = map(float, v)
        p = [x for x in p if not np.isnan(x)]
        if np.isnan(s) or not p:
            left += 1
            continue
        inside &= s <= max(p) if metric == "new" else s >= min(p)
        if metric in STRICT:
            strict &= STRICT[metric](s)
            used += 1
    if rung[f] != "exact":
        g0, g1, sd = map(float, re.search(rf"noise {rung[f]} gain=(\S+)->(\S+) pix_sd_ratio_median=(\S+)", open(f"{sys.argv[3]}/{f}.log").read()).groups())
        # a nan noise fit fails the noise clause
        strict &= abs(g1 / g0 - 1) <= 0.05 and abs(sd - 1) <= 0.05
    if not used:
        print(f"{f} strict undefined single-draw undefined left out {left}")
        continue
    ns += strict
    nd += inside
    print(f"{f} strict {'pass' if strict else 'fail'} single-draw {'inside' if inside else 'outside'} left out {left}")
print(f"strict pass {ns} of {len(files)}, single-draw inside {nd} of {len(files)}")
