"""every size drawn is the one in its file, medians are those of gate3b.py and the verdict is look.py's
usage: test_ratios.py, then what ratios.py reads"""
import csv
import pathlib
import sys
import tempfile
import numpy as np
from common import NINE, gate, table, verdict
from ratios import EXACT, LOSSY, STORES, draw

# ten of forty recordings are stored with loss and lose cells
# all forty pass by their medians, so only the ten alone can show it
with tempfile.TemporaryDirectory() as d:
    m, r = pathlib.Path(d, "m.tsv"), pathlib.Path(d, "r.tsv")
    for bad, holds in (.2, False), (.6, True):
        rows = [(i, *k, 0 if k[1] == "new" else 1 if i >= 10 else bad if k[1] == "matched" else .9, .5, .5) for i in range(40) for k in NINE]
        m.write_text("".join("\t".join(map(str, row)) + "\n" for row in [("file", "tool", "metric", "store", "a", "b"), *rows]))
        r.write_text("file\tratio\trung\n" + "".join(f"{i}\t25\t{'N20' if i < 10 else 'exact'}\n" for i in range(40)))
        assert gate(m, r)[2] and verdict(m, r) == holds, bad
    # no verdict when a measure or a recording is missing or one comes twice
    lines = m.read_text().splitlines(True)
    for name, broken in ("a lost measure", lines[:-1]), ("a lost recording", lines[:-9]), ("a doubled recording", lines + lines[-9:]):
        m.write_text("".join(broken))
        try:
            verdict(m, r)
        except AssertionError:
            continue
        sys.exit(f"{name} went unseen")

baselines, blosc, *stores = sys.argv[1:]
stores, codecs = stores[:4], stores[4:]
fig = draw(*sys.argv[1:])
ax = fig.axes[0]
drawn, middle = {}, {}
for line in ax.lines:
    codec, _, row = (line.get_gid() or "").rpartition(" ")
    if row == "median":
        middle[codec] = line.get_ydata()[0]
    elif codec:
        drawn.setdefault(codec, []).extend(line.get_ydata())
text = [t.get_text() for t in ax.texts]
want = {c: [] for c in EXACT}
for r in csv.DictReader(open(baselines)):
    if "/test/" in r["file"] and r["roundtrip_ok"] == "True":
        want[r["codec"]].append(float(r["ratio"]))
test = max(map(len, want.values()))
if blosc != "-":
    with open(blosc) as src:
        rerun = list(csv.DictReader(src, delimiter="\t"))
    assert len(rerun) == test and all(row["exact"] == "1" for row in rerun)
    want["zarr2_blosc"] = [float(row["typed_ratio"]) for row in rerun]
    assert round(middle["zarr2_blosc"], 2) == 1.40
for store, r, m in zip(STORES, stores[::2], stores[1::2]):
    want[store] = [float(row[1]) for row in table(r)]
    if store in middle:
        assert abs(middle[store] - gate(m, r)[1]) < 5.1e-3, store
        assert f"{'passes' if verdict(m, r) else 'fails'} the\nfair rule" in text, store
for d in codecs:
    for codec, (folder, _, file) in LOSSY.items():
        want[codec] = [float(row[1]) for row in table(pathlib.Path(d, folder, file))]
for codec, values in want.items():
    if codec in STORES and codec not in middle:
        assert not drawn.get(codec), codec
        continue
    assert sorted(values) == sorted(drawn[codec]) and middle[codec] == np.median(values), codec
    assert codec in LOSSY or len(values) == test or f"{len(values)} of {test}\nfiles exact" in text, codec
    assert f"{np.median(values):.3g}" in text, codec
    print(f"ratios: {codec} {len(values)} recordings, median {middle[codec]:.4g}")
