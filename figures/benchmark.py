"""the recordings of the benchmark at a glance, one row for each lab
SHAPES.tsv is what shapes.py writes
a file belongs to the half whose folder it lies in, test or dev
usage: benchmark.py OUT SHAPES.tsv
writes OUT.pdf and OUT.png"""
import collections
import pathlib
from common import COLOUR, GREY, TWO, by_lab, lab_row, main, plt, table

HALVES = {"test": "Test half", "dev": "Tuning half"}
COLUMNS = {"Species": ("species", .18), "Signal": ("signal", .315), "Indicator": ("indicator", .525),
           "Microscope": ("microscope", .755)}


def draw(path):
    rows = [(pathlib.Path(file), tuple(map(int, shape))) for file, *shape in table(path)]
    shapes = {h: {p.stem: shape for p, shape in rows if p.parts[0] == h} for h in HALVES}
    assert sum(map(len, shapes.values())) == len(rows), "a file lies in neither half or its name comes twice"
    fig, (words, size, length) = plt.subplots(1, 3, figsize=(TWO, 3.3), sharey=True, layout="constrained",
                                              width_ratios=(4.1, 1, 1))
    for name, (_, x) in COLUMNS.items():
        words.text(x, -1.2, name, color=GREY, va="center")
    y = 0
    for half, title in HALVES.items():
        n = len(shapes[half])
        words.text(0, y, f"{title}, {n} recordings", weight="bold", va="center")
        for lab, names in by_lab(shapes[half]).items():
            y += 1
            row = lab_row(names[0])
            words.plot(.008, y, "o", ms=4, color=COLOUR[lab])
            words.text(.025, y, f"{lab} ({len(names)})", va="center")
            for key, x in COLUMNS.values():
                words.text(x, y, row[key], va="center")
            for ax, value in (size, lambda s: s[1] * s[2]), (length, lambda s: s[0]):
                count = collections.Counter(value(shapes[half][name]) for name in names)
                ax.plot(list(count), [y] * len(count), "o", ms=4, color=COLOUR[lab], gid=f"{half} {lab}")
        y += 1.6
    words.set(xlim=(0, 1), ylim=(y - .9, -1.8))
    words.axis("off")
    for ax, title in (size, "Pixels in a frame"), (length, "Frames"):
        ax.set_xscale("log")
        ax.set_xlabel(title)
        ax.margins(x=.12)
        ax.xaxis.set_major_formatter("{x:,.0f}")
        ax.grid(axis="x")
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="y", length=0, labelleft=False)
    return fig


if __name__ == "__main__":
    main(draw, __doc__)
