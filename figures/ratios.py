"""how many times smaller than raw every codec makes every recording of the test half
exact codecs come from BASELINES.csv, where a file that did not come back bit for bit is left out
each lossy store has two files: R.tsv with a size for each recording, M.tsv with its measures under the fair rule
the verdict under its name is look.py's: the rule on all recordings and on those stored with loss alone
a store without files keeps an empty column
usage: ratios.py OUT BASELINES.csv FIRST_R.tsv FIRST_M.tsv [SECOND_R.tsv SECOND_M.tsv]
writes OUT.pdf and OUT.png"""
import csv
import pathlib
import numpy as np
from common import COLOUR, GREY, INK, TWO, by_lab, lab, main, plt, table, verdict

EXACT = {"zarr2_blosc": "Zarr 2\n(Blosc)", "zarr3_zstd0": "Zarr 3\n(zstd)", "gzip9": "gzip", "zstd19": "zstd",
         "zstd22long": "zstd,\nlong", "ffv1": "FFV1", "x265": "x265", "jxl": "JPEG XL"}
STORES = "First store", "Second store"


def draw(baselines, *stores):
    assert len(stores) in (2, 4), __doc__
    sizes = {name: {} for name in EXACT}
    test = set()
    for r in csv.DictReader(open(baselines)):
        if "test" in pathlib.Path(r["file"]).parts:
            name = pathlib.Path(r["file"]).stem
            test.add(name)
            if r["roundtrip_ok"] == "True":
                sizes[r["codec"]][name] = float(r["ratio"])
    sizes = dict(sorted(sizes.items(), key=lambda s: np.median(list(s[1].values()))))
    names, notes = dict(EXACT), {}
    for store, r, m in zip(STORES, stores[::2], stores[1::2]):
        found = {row[0]: float(row[1]) for row in table(r)}
        assert found.keys() == test, f"{r} is not the test half: {sorted(found.keys() ^ test)}"
        sizes[store] = found
        notes[store] = f"{'passes' if verdict(m, r) else 'fails'} the\nfair rule"
    labs = list(by_lab(test))
    fig, ax = plt.subplots(figsize=(TWO, 3.3), layout="constrained")
    for x, codec in enumerate([*sizes, *(s for s in STORES if s not in sizes)]):
        x += .5 * (codec in STORES)
        found = sizes.get(codec, {})
        for i, l in enumerate(labs):
            y = [v for name, v in found.items() if lab(name) == l]
            ax.plot([x + (i - (len(labs) - 1) / 2) * .115] * len(y), y, "o", ms=2.8, mew=.3, mec="white",
                    color=COLOUR[l], gid=f"{codec} {l}")
        note = notes.get(codec, "" if found else "not run yet")
        if found:
            mid = np.median(list(found.values()))
            ax.plot([x - .42, x + .42], [mid, mid], color=INK, lw=1, gid=f"{codec} median")
            ax.annotate(f"{mid:.3g}", (x, 1), (0, 0), xycoords=("data", "axes fraction"), textcoords="offset points",
                        ha="center", weight="bold")
            if len(found) < len(test):
                note = f"{len(found)} of {len(test)}\nfiles exact"
        ax.annotate(names.get(codec, codec), (x, 0), (0, -5), xycoords=("data", "axes fraction"),
                    textcoords="offset points", ha="center", va="top")
        ax.annotate(note, (x, 0), (0, -25), xycoords=("data", "axes fraction"), textcoords="offset points",
                    ha="center", va="top", color=GREY)
    ax.axvline(len(EXACT) - .25, color=GREY, lw=.6)
    ax.set_yscale("log")
    ax.set_yticks([1, 2, 5, 10, 20, 50, 100, 200], ["1", "2", "5", "10", "20", "50", "100", "200"])
    ax.minorticks_off()
    ax.set(ylabel="Times smaller than raw", xlim=(-.6, len(EXACT) + len(STORES) + .1), xticks=[])
    ax.grid(axis="y")
    fig.legend(handles=[*(plt.Line2D([], [], color=COLOUR[l], marker="o", ms=3.6, ls="", label=l) for l in labs),
                        plt.Line2D([], [], color=INK, lw=1, label="median, also in numbers")],
               loc="outside upper center", ncols=8, frameon=False, handletextpad=.3, columnspacing=1.4, borderaxespad=0)
    return fig


if __name__ == "__main__":
    main(draw, __doc__)
