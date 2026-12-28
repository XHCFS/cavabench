"""the fair rule recording by recording, one panel for each of its nine measures
a dot is one recording: the store's value less the mean of its second recordings, signed so that right is closer
the lowest row is the median with its 95% interval, both from gate3b.py
a measure fails when the interval reaches below the limit, its median is then an open circle
usage: fair.py OUT METRICS.tsv
writes OUT.pdf and OUT.png"""
import numpy as np
from common import (COLOUR, DASHED, FLOOR, GREY, INK, MASKS, MEASURES, PROGRAMS, TWO, boot, by_lab, gaps, main, plt,
                    table)


def draw(metrics):
    found = gaps(metrics)
    labs = by_lab({r[0] for r in table(metrics)})
    last = len(labs) + .6
    fig, axes = plt.subplots(2, 5, figsize=(TWO, 1.4 + .3 * len(labs)), sharey=True, layout="constrained")
    panels = [(ax, tool, metric, title) for row, tool in zip(axes, PROGRAMS)
              for ax, (metric, title) in zip(row, MEASURES.items())] + [(axes[0, 4], "fm", "fm", MASKS)]
    for ax, tool, metric, title in panels:
        values, limit = found[tool, metric], FLOOR[metric]
        assert values, f"{tool} {metric}: no recording has a value"
        ax.axvline(limit, **DASHED, zorder=1)
        for y, (l, names) in enumerate(labs.items()):
            d = sorted(values[n] for n in names if n in values)
            # side by side in the row, so that equal values stay apart
            spread = np.linspace(-.24, .24, len(d)) if len(d) > 1 else np.zeros(len(d))
            ax.plot(d, y + spread, "o", ms=2.8, mew=.3, mec="white", color=COLOUR[l], gid=f"dots {l}")
        mid, low, high = boot(np.array(list(values.values())))
        ax.plot([low, high], [last, last], color=INK, lw=1.4, gid="interval")
        ax.plot(mid, last, "o", ms=4, color=INK, mfc=INK if low >= limit else "white", mew=1, gid="median")
        ax.set_gid(f"{tool} {metric}")
        ax.set_title(f"{title}\n{len(values)} recordings, {'passes' if low >= limit else 'fails'}", loc="left")
        ax.grid(axis="x")
        ax.margins(x=.08)
        # steps this close to each other give every range two to four numbers, so they never touch
        ax.locator_params(axis="x", nbins=3, steps=[1, 1.5, 2, 3, 4, 5, 6, 8, 10])
        ax.xaxis.set_major_formatter(lambda x, _: f"{x:g}".replace("-", "\N{MINUS SIGN}"))
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="y", length=0)
    axes[0, 0].set(yticks=[*range(len(labs)), last], yticklabels=[*labs, "Median"], ylim=(last + .6, -.6))
    for ax, program in zip(axes[:, 0], PROGRAMS.values()):
        ax.set_ylabel(program, weight="bold")
    key = axes[1, 4]
    key.axis("off")
    dot = dict(color=INK, marker="o", ms=4, lw=1.4)
    key.legend(handles=[plt.Line2D([], [], color=GREY, marker="o", ms=2.8, ls="", label="one recording"),
                        plt.Line2D([], [], label="median, 95% interval", **dot),
                        plt.Line2D([], [], mfc="white", label="fails, reaches\nbelow the limit", **dot),
                        plt.Line2D([], [], label="limit", **DASHED)],
               loc="center left", frameon=False, borderaxespad=0, handlelength=1.8)
    fig.supxlabel("Closeness to the original, store less a second recording (right is closer)", fontsize=6.5)
    return fig


if __name__ == "__main__":
    main(draw, __doc__)
