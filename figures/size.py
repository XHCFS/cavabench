"""size of the second store's files against how close the analysis stays, one panel for each measure of the fair rule
FOLDER holds m_N20.tsv, r_N20.tsv and the same for N40 and N80, as metrics_tsv.py writes them
the medians, intervals and limits are those of gate3b.py
usage: size.py OUT FOLDER
writes OUT.pdf and OUT.png"""
import numpy as np
from common import DASHED, FLOOR, GREY, MASKS, MEASURES, ONE, PROGRAMS, STORE, boot, both, gaps, main, plt

RUNGS = "N20", "N40", "N80"


def draw(folder):
    found = [gaps(f"{folder}/m_{rung}.tsv") for rung in RUNGS]
    ratios = [both(f"{folder}/m_{rung}.tsv", f"{folder}/r_{rung}.tsv")[1] for rung in RUNGS]
    size = np.array([np.median([float(r[1]) for r in rows]) for rows in ratios])
    assert (np.diff(size) > 0).all(), f"median sizes {size} do not grow from {RUNGS[0]} to {RUNGS[-1]}"
    fig, axes = plt.subplots(5, 2, figsize=(ONE, 5.9), sharex=True, sharey="row", layout="constrained")
    panels = [(ax, tool, metric, title) for row, (metric, title) in zip(axes, MEASURES.items())
              for ax, tool in zip(row, PROGRAMS)] + [(axes[4, 0], "fm", "fm", MASKS)]
    for ax, tool, metric, title in panels:
        assert all(f[tool, metric] for f in found), f"{tool} {metric}: a size without a value"
        mid, low, high = np.array([boot(np.array(list(f[tool, metric].values()))) for f in found]).T
        limit = FLOOR[metric]
        ax.axhline(limit, **DASHED, zorder=1)
        ax.errorbar(size, mid, (mid - low, high - mid), color=STORE, lw=1.4, elinewidth=.9, capsize=2, marker="o", ms=3.6)
        fails = low < limit
        ax.plot(size[fails], mid[fails], "o", ms=3.8, mfc="white", mec=STORE, mew=1.1, zorder=4, gid="fails")
        ax.set_gid(f"{tool} {metric}")
        ax.set_title(title + " (fewer is up)" * (metric == "new"), loc="left", pad=3)
        ax.annotate(f"limit \N{MINUS SIGN}{-limit:g}", (0, limit), (2, -2), xycoords=("axes fraction", "data"),
                    textcoords="offset points", va="top", fontsize=6, color=GREY)
    for ax, _, metric, _ in panels:
        bottom, top = ax.get_ylim()
        # room for the word under the line
        ax.set_ylim(min(bottom, FLOOR[metric] - .2 * (top - FLOOR[metric])), top)
        ax.set_xscale("log")
        ax.margins(x=.15)
        ax.set_xticks([20, 40, 80], ["20", "40", "80"])
        ax.minorticks_off()
        ax.grid(axis="y")
    for ax, name in zip(axes[0], PROGRAMS.values()):
        ax.annotate(name, (0, 1), (0, 16), xycoords="axes fraction", textcoords="offset points", weight="bold")
    axes[3, 1].tick_params(labelbottom=True)
    key = axes[4, 1]
    key.axis("off")
    dot = dict(color=STORE, marker="o", lw=1.4)
    key.legend(handles=[plt.Line2D([], [], ms=3.6, label="median, 95% interval", **dot),
                        plt.Line2D([], [], ms=3.8, mfc="white", mew=1.1, label="fails, reaches below limit", **dot),
                        plt.Line2D([], [], label="limit", **DASHED)],
               loc="center left", frameon=False, borderaxespad=0, handlelength=2)
    fig.supxlabel("Times smaller than raw", fontsize=6.5)
    fig.supylabel("Closeness to the original, store less a second recording", fontsize=6.5)
    return fig


if __name__ == "__main__":
    main(draw, __doc__)
