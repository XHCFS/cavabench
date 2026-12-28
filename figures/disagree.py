"""the programs against themselves: what they find again of one recording in a second recording of the same activity
METRICS.tsv is gate3b.py's, its last two columns are the two second recordings of the first run on the test half
a dot is the first one, whose noise is its own
a ring is the other one, which shares half of its noise with the original
CUT.txt names the recordings where the noise was cut off at the dark level, so neither is a valid second recording
the dashed lines are the least the strict rule asks of a store
usage: disagree.py OUT METRICS.tsv CUT.txt
writes OUT.pdf and OUT.png"""
import pathlib
import numpy as np
from common import COLOUR, DASHED, GREY, MEASURES, PROGRAMS, TWO, by_lab, lab, main, measures, plt

STRICT = {"matched": .98, "corr": .99}


def draw(metrics, cut):
    rows, cut = measures(metrics), set(pathlib.Path(cut).read_text().split())
    assert cut <= {r[0] for r in rows}, f"{cut} names recordings that {metrics} does not have"
    # inside a lab the cut ones come last
    order = [n for names in by_lab({r[0] for r in rows}).values() for n in sorted(names, key=lambda n: (n in cut, n))]
    at, x = {}, 0
    for i, name in enumerate(order):
        x += 1 + 1.2 * (i > 0 and lab(name) != lab(order[i - 1]))
        at[name] = x
    fig, axes = plt.subplots(2, 2, figsize=(TWO, 3.7), sharex=True, sharey=True, layout="constrained")
    for row, (metric, limit) in zip(axes, STRICT.items()):
        for ax, (tool, program) in zip(row, PROGRAMS.items()):
            pairs = {r[0]: np.array(r[4:6], float) for r in rows if r[1:3] == [tool, metric]}
            for name in sorted(cut):
                ax.axvspan(at[name] - .5, at[name] + .5, color="#efefef", lw=0, zorder=0)
            ax.axhline(limit, **DASHED, zorder=1)
            ax.annotate(f"strict rule, {limit:g}", (1, limit), (0, 5), xycoords=("axes fraction", "data"),
                        textcoords="offset points", ha="right", va="bottom", color=GREY)
            for name, pair in pairs.items():
                colour = COLOUR[lab(name)]
                ax.plot([at[name]] * 2, pair, color=colour, lw=.6, alpha=.6, zorder=2)
                ax.plot(at[name], pair[1], "o", ms=3, mfc="white", mec=colour, mew=.8, gid=f"other {name}", zorder=3)
                ax.plot(at[name], pair[0], "o", ms=3.4, color=colour, mew=0, gid=f"own {name}", zorder=4)
            ax.set_gid(f"{tool} {metric}")
            used = sum(not np.isnan(p).all() for p in pairs.values())
            ax.set_title(f"{program}, {MEASURES[metric].lower()}, {used} of {len(pairs)} recordings", loc="left", pad=4)
            ax.set(ylim=(-.05, 1.19), xlim=(0, x + 1))
            ax.grid(axis="y")
    labs = by_lab(order)
    centres = [np.mean([at[n] for n in names]) for names in labs.values()]
    for ax in axes[1]:
        ax.set_xticks(centres, labs, rotation=35, ha="right", rotation_mode="anchor")
    axes[0, 0].set(ylabel="Share", yticks=np.linspace(0, 1, 6))
    axes[1, 0].set_ylabel("Median correlation")
    mark = dict(color=GREY, marker="o", ls="")
    fig.legend(handles=[plt.Line2D([], [], ms=3.4, label="second recording with noise of its own", **mark),
                        plt.Line2D([], [], ms=3, mfc="white", mew=.8, label="one that shares half its noise", **mark),
                        plt.Rectangle((0, 0), 1, 1, color="#efefef", label="noise cut off, not a valid comparison")],
               loc="outside upper center", ncols=3, frameon=False, borderaxespad=0)
    return fig


if __name__ == "__main__":
    main(draw, __doc__)
