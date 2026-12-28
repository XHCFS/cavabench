"""medians, intervals, limits and verdicts equal those gate3b.py prints, every dot equals the file
usage: test_fair.py METRICS.tsv"""
import pathlib
import sys
import tempfile
import numpy as np
from common import NINE, check, gate, lab, table
from fair import draw

metrics = sys.argv[1]
names = sorted({r[0] for r in table(metrics)})
rng = np.random.default_rng(0)
with tempfile.TemporaryDirectory() as d:
    # the numbers under the axes stay apart for a store far from the original and for a close one
    made_up = pathlib.Path(d, "m.tsv")
    for spread in .005, .02, 1:
        rows = [f"{n} {tool} {metric} {.5 + spread * rng.normal()} .5 .5\n" for n in names for tool, metric in NINE]
        made_up.write_text("file tool metric store a b\n" + "".join(rows))
        check(draw(made_up))
fig = draw(metrics)
panels = {ax.get_gid(): ax for ax in fig.axes if ax.get_gid()}
with tempfile.TemporaryDirectory() as d:
    # gate3b.py wants sizes too, they play no part here
    ratios = pathlib.Path(d, "r.tsv")
    ratios.write_text("a 1\n")
    printed = gate(metrics, ratios)[0]
assert printed.keys() == panels.keys() and len(printed) == 9, printed
for name, (files, *numbers, passes) in printed.items():
    ax = panels[name]
    lines = {line.get_gid(): line for line in ax.lines}
    low, high = lines["interval"].get_xdata()
    drawn = lines["median"].get_xdata()[0], low, high, ax.lines[0].get_xdata()[0]
    assert np.allclose(drawn, numbers, rtol=0, atol=5.1e-5), (name, drawn, numbers)
    word = "passes" if passes else "fails"
    assert ax.get_title(loc="left").endswith(f"\n{files} recordings, {word}"), name
    assert (lines["median"].get_markerfacecolor() == "white") == (word == "fails"), name
    want = {}
    for row in table(metrics):
        store, *pairs = map(float, row[3:])
        pairs = [p for p in pairs if p == p]
        if " ".join(row[1:3]) == name and store == store and pairs:
            d = store - sum(pairs) / len(pairs)
            want.setdefault(lab(row[0]), []).append(-d if row[2] == "new" else d)
    dots = {g[5:]: sorted(line.get_xdata()) for g, line in lines.items() if g and g.startswith("dots ")}
    assert {l for l, v in dots.items() if v} == want.keys(), name
    for l, values in want.items():
        assert np.allclose(sorted(values), dots[l], rtol=0, atol=1e-8), (name, l)
    print(f"fair: {name:11} {files} dots, {drawn[0]:+.4f} [{low:+.4f}, {high:+.4f}] {word}")
