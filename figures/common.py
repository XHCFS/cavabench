"""what the figures share: the labs with their colours, the names of the measures, the look and the saving
labs.tsv finds the lab of a recording by the first letters of its file name
the seven labs of the test half have a colour, the others are grey
the store is blue in every figure"""
import csv
import itertools
import pathlib
import re
import subprocess
import sys
import tempfile
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.text import Text

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "analysis"))
from gate3b import FLOOR, boot, gap

STORE, INK, GREY, GRID = "#257de0", "#191919", "#666666", "#e7e7e7"
ONE, TWO = 85 / 25.4, 180 / 25.4
DASHED = dict(color=GREY, lw=.9, ls=(0, (4, 2.5)))
PROGRAMS = {"s2p": "Suite2p", "cm": "CaImAn"}
MEASURES = {"matched": "Cells found again", "new": "New cells", "corr": "Trace correlation", "f1": "Event F1"}
MASKS = "Traces, same masks"
NINE = [*itertools.product(PROGRAMS, MEASURES), ("fm", "fm")]
LABS = list(csv.DictReader(open(HERE / "labs.tsv"), delimiter="\t"))
ORDER = list(dict.fromkeys(l["lab"] for l in LABS))
COLOUR = {l["lab"]: l["colour"] for l in LABS}

plt.rcParams.update({"font.size": 6.5, "axes.titlesize": 6.5, "axes.labelsize": 6.5, "legend.fontsize": 6.5,
                     "xtick.labelsize": 6.5, "ytick.labelsize": 6.5, "pdf.fonttype": 42, "axes.edgecolor": GREY,
                     "text.color": INK, "axes.labelcolor": INK, "axes.titlecolor": INK, "xtick.color": GREY,
                     "ytick.color": GREY, "xtick.labelcolor": INK, "ytick.labelcolor": INK, "axes.linewidth": .6,
                     "xtick.major.size": 2, "ytick.major.size": 2, "xtick.major.width": .6, "ytick.major.width": .6,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True,
                     "grid.color": GRID, "grid.linewidth": .6})


def lab_row(name):
    return next(l for l in LABS if name.startswith(l["prefix"]))


def lab(name):
    return lab_row(name)["lab"]


def by_lab(names):
    # {lab: names} in the order of labs.tsv
    names = sorted(names, key=lambda n: (ORDER.index(lab(n)), n))
    return {l: list(g) for l, g in itertools.groupby(names, lab)}


def table(path):
    return [l.split() for l in pathlib.Path(path).read_text().splitlines()[1:]]


def measures(path):
    # the rows of METRICS.tsv, nine for every recording and each of them once
    # gate3b.py judges whatever rows it is given, so a lost or doubled one has to be noticed here
    rows = table(path)
    want = sorted((name, *key) for name in {r[0] for r in rows} for key in NINE)
    assert sorted(tuple(r[:3]) for r in rows) == want, f"{path} does not hold each of the nine measures once for every recording"
    return rows


def both(metrics, ratios):
    # the rows of the two files of a store, which have to name the same recordings
    rows, sizes = measures(metrics), table(ratios)
    assert sorted(r[0] for r in sizes) == sorted({r[0] for r in rows}), f"{metrics} and {ratios} name different recordings"
    return rows, sizes


def gaps(path):
    # {(program, measure): {recording: how much closer the store is than a second recording}}
    # as gate3b.py reads the file: a recording without a value is left out
    out = {}
    for name, tool, metric, store, a, b in measures(path):
        values = out.setdefault((tool, metric), {})
        d = gap(metric, float(store), float(a), float(b))
        if d == d:
            values[name] = d
        elif float(store) != float(store) and (float(a) == float(a) or float(b) == float(b)):
            print(f"warning: {path} {tool} {metric} leaves out {name}, only the store has no value", file=sys.stderr)
    return out


def gate(metrics, ratios):
    # what gate3b.py prints of the two files
    # {"program measure": (files, median, low end, high end, limit, passes)}, the median size and the verdict
    text = subprocess.run([sys.executable, HERE.parent / "analysis/gate3b.py", metrics, ratios], capture_output=True,
                          text=True, check=True).stdout
    line = r"(\w+ \w+) files (\d+) left out \d+ median d (\S+) \[(\S+), (\S+)\] floor (\S+) (pass|FAIL)"
    printed = {m[0]: (int(m[1]), *map(float, m[2:6]), m[6] == "pass") for m in re.findall(line, text)}
    return printed, float(re.search(r"ratio files \d+ median (\S+)x", text)[1]), text.split()[-1] == "PASS"


def verdict(metrics, ratios, size=True):
    # as look.py gives it: the rule has to hold on all recordings and on those stored with loss alone
    # one that is stored exactly scores full marks and would lift the medians
    # without size only the nine measures count, not the condition of 20 times
    rows, sizes = both(metrics, ratios)
    sizes = [r for r in sizes if r[2:3] != ["exact"]]
    names = {r[0] for r in sizes}
    with tempfile.TemporaryDirectory() as d:
        parts = f"{d}/m.tsv", f"{d}/r.tsv"
        for path, part in zip(parts, ([r for r in rows if r[0] in names], sizes)):
            pathlib.Path(path).write_text("".join("\t".join(r) + "\n" for r in part))
        return bool(sizes) and all(passed if size else len(held) == 9 and all(x[-1] for x in held.values()) for held, _, passed in (gate(metrics, ratios), gate(*parts)))


def words(fig):
    # every text that is drawn, with its box
    # matplotlib also keeps labels for ticks beyond the ends of an axis and never draws them
    fig.canvas.draw()
    beyond = set()
    for ax in fig.axes:
        for axis in ax.xaxis, ax.yaxis:
            low, high = sorted(axis.get_view_interval())
            beyond |= {l for t in axis.get_major_ticks() if not low <= t.get_loc() <= high for l in (t.label1, t.label2)}
    seen = [t for t in fig.findobj(Text) if t.get_text().strip() and t.get_visible() and t not in beyond]
    return [(t, t.get_window_extent()) for t in seen]


def check(fig):
    # no point outside its panel, no text cut off and none on another one
    # a slanted text fills only part of its box, so it is left out of the second check
    for ax in fig.axes:
        (left, right), (low, high) = sorted(ax.get_xlim()), sorted(ax.get_ylim())
        for line in ax.lines:
            if line.get_transform() == ax.transData:
                x, y = np.asarray(line.get_xydata(), float).T
                assert not ((x < left) | (x > right) | (y < low) | (y > high)).any(), f"{line.get_gid()} leaves its panel"
    boxes = words(fig)
    for t, b in boxes:
        assert b.x0 >= 0 and b.y0 >= 0 and b.x1 <= fig.bbox.x1 and b.y1 <= fig.bbox.y1, f"`{t.get_text()}` is cut off"
    for (s, a), (t, b) in itertools.combinations([x for x in boxes if x[0].get_rotation() % 90 == 0], 2):
        wide, high = min(a.x1, b.x1) - max(a.x0, b.x0), min(a.y1, b.y1) - max(a.y0, b.y0)
        assert wide < 1 or high < 1, f"`{s.get_text()}` lies on `{t.get_text()}`"


def main(draw, usage):
    # OUT first, then what the figure reads
    if len(sys.argv) < 3:
        sys.exit(usage)
    fig = draw(*sys.argv[2:])
    check(fig)
    # without a date the same input gives the same file
    fig.savefig(f"{sys.argv[1]}.pdf", metadata={"CreationDate": None})
    fig.savefig(f"{sys.argv[1]}.png", dpi=300)
