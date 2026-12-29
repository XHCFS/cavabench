"""the four measures that depend on the mask overlap, with cells matched at 0.5 in place of 0.8
M.tsv is a table of metrics_tsv.py, ROOT/<file>.log the logs it was made from and N20 the name of its store there
s2p_compare.py matches down to 0.5, so its pairs= is the number of cells found again at 0.5
a value of M.tsv that is not in the log is an error, as when the store was read as the exact movie
gate3b.py reads the output
usage: overlap.py ROOT M.tsv N20 > OUT.tsv"""
import re, sys

assert len(sys.argv) == 4, __doc__
root, table, store = sys.argv[1:]
print("file", "tool", "metric", "store", "a", "b", sep="\t")
for row in open(table).read().splitlines()[1:]:
    f, tool, metric, *strict = row.split()
    if metric not in ("matched", "new"):
        continue
    log, out = open(f"{root}/{f}.log").read(), []
    for name, value in zip((store, "A2", "B2"), strict):
        if value == "nan":
            out.append(value)
            continue
        line, = re.findall(rf"^{tool} {re.escape(name)} (.*)$", log, re.M)
        w = dict(re.findall(r"(\w+)=(\S+)", line))
        assert float(w[metric]) == float(value), (f, tool, name, metric)
        cells, found, again = int(w["A"]), int(w["B"]), int(w.get("pairs", 0))
        out.append(f"{(again if metric == 'matched' else found - again) / cells:.6f}")
    print(f, tool, metric, *out, sep="\t")
