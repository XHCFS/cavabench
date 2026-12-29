"""how many times smaller than raw every codec makes every recording of the test half
exact codecs come from BASELINES.csv, where a file that did not come back bit for bit is left out
BLOSC.tsv replaces the byte-input Blosc series with the typed rerun. Use - for the archived plot.
each lossy store has two files: R.tsv with a size for each recording, M.tsv with its measures under the fair rule
the verdict under its name is look.py's: the rule on all recordings and on those stored with loss alone
a store without files keeps an empty column
CODECS is results/codecs, with it the codecs of today with loss stand between the exact ones and the stores
the Anscombe codec has the sizes of the recordings themselves there, x265 those of the halves that the rule tests, like the stores
usage: ratios.py OUT BASELINES.csv BLOSC.tsv FIRST_R.tsv FIRST_M.tsv [SECOND_R.tsv SECOND_M.tsv [CODECS]]
writes OUT.pdf and OUT.png"""
import csv
import pathlib
import numpy as np
from common import COLOUR, GREY, INK, TWO, by_lab, lab, main, plt, table, verdict

EXACT = {"zarr2_blosc": "Zarr 2\n(Blosc)", "zarr3_zstd0": "Zarr 3\n(zstd)", "gzip9": "gzip", "zstd19": "zstd",
         "zstd22long": "zstd,\nlong", "ffv1": "FFV1", "x265": "x265", "jxl": "JPEG XL"}
STORES = "First store", "Second store"
# folder in CODECS, name, and the file of its sizes
LOSSY = {"Anscombe zstd": ("anscombe-zstd", "Anscombe\n(zstd)", "s_N1.tsv"), "Anscombe Blosc": ("anscombe-blosc", "Anscombe\n(Blosc)", "s_N1.tsv"),
         "x265 with loss": ("x265", "x265\n20x", "r_N20.tsv")}


def draw(baselines, blosc, *stores):
    stores, codecs = stores[:4], [pathlib.Path(p) for p in stores[4:]]
    assert len(stores) in (2, 4) and len(codecs) < 2, __doc__
    sizes = {name: {} for name in EXACT}
    test = set()
    for r in csv.DictReader(open(baselines)):
        if "test" in pathlib.Path(r["file"]).parts:
            name = pathlib.Path(r["file"]).stem
            test.add(name)
            if r["roundtrip_ok"] == "True":
                sizes[r["codec"]][name] = float(r["ratio"])
    if blosc != "-":
        typed = {}
        with open(blosc) as src:
            for row in csv.DictReader(src, delimiter="\t"):
                name = pathlib.Path(row["file"]).stem
                assert name not in typed and row["exact"] == "1", name
                typed[name] = float(row["typed_ratio"])
        assert typed.keys() == test, f"{blosc} differs from test half: {sorted(typed.keys() ^ test)}"
        sizes["zarr2_blosc"] = typed
    sizes = dict(sorted(sizes.items(), key=lambda s: np.median(list(s[1].values()))))
    names, notes = dict(EXACT), {}
    for d in codecs:
        names |= {s: s.replace(" ", "\n") for s in STORES}
        for codec, (folder, title, file) in LOSSY.items():
            r = next((d / folder).glob("r_*.tsv"))
            sizes[codec] = {row[0]: float(row[1]) for row in table(d / folder / file)}
            assert sizes[codec].keys() <= test, folder
            names[codec] = title
            notes[codec] = "meets\nthe nine" if verdict(r.with_name("m" + r.name[1:]), r, size=False) else "fails\nthe nine"
    for store, r, m in zip(STORES, stores[::2], stores[1::2]):
        found = {row[0]: float(row[1]) for row in table(r)}
        assert found.keys() == test, f"{r} is not the test half: {sorted(found.keys() ^ test)}"
        sizes[store] = found
        notes[store] = f"{'passes' if verdict(m, r) else 'fails'} the\nfair rule"
    labs = list(by_lab(test))
    fig, ax = plt.subplots(figsize=(TWO, 3.3), layout="constrained")
    for x, codec in enumerate([*sizes, *(s for s in STORES if s not in sizes)]):
        x += .5 * (codec not in EXACT) + .5 * (bool(codecs) and codec in STORES) + .1 * (codec == "Anscombe Blosc")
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
            if codec in EXACT and len(found) < len(test):
                note = f"{len(found)} of {len(test)}\nfiles exact"
        ax.annotate(names.get(codec, codec), (x, 0), (0, -5), xycoords=("data", "axes fraction"),
                    textcoords="offset points", ha="center", va="top")
        ax.annotate(note, (x, 0), (0, -25), xycoords=("data", "axes fraction"), textcoords="offset points",
                    ha="center", va="top", color=GREY)
    for x in (len(EXACT) - .25, *(len(EXACT) + len(LOSSY) + .25 for _ in codecs)):
        ax.axvline(x, color=GREY, lw=.6)
    ax.set_yscale("log")
    ax.set_yticks([1, 2, 5, 10, 20, 50, 100, 200], ["1", "2", "5", "10", "20", "50", "100", "200"])
    ax.minorticks_off()
    ax.set(ylabel="Times smaller than raw", xlim=(-.6, len(sizes | dict.fromkeys(STORES)) + .1 + .5 * bool(codecs)), xticks=[])
    ax.grid(axis="y")
    fig.legend(handles=[*(plt.Line2D([], [], color=COLOUR[l], marker="o", ms=3.6, ls="", label=l) for l in labs),
                        plt.Line2D([], [], color=INK, lw=1, label="median, also in numbers")],
               loc="outside upper center", ncols=8, frameon=False, handletextpad=.3, columnspacing=1.4, borderaxespad=0)
    return fig


if __name__ == "__main__":
    main(draw, __doc__)
