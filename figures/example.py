"""one frame and one cell in the original, in the decoded store and in a second recording
FOLDER is one of pipe.sh's with its movies: A1.npy the original, STORE.npy the decoded one, A2.npy the second recording
and beside each its suite2p folder: sA1, sSTORE, sA2
the cell is the one of median skewness among those suite2p accepts in the original, so nobody picks it
in the other two it is the accepted cell that overlaps it most, by half or more, and `not found` when there is none
the frame is the one where the cell's trace in the original is highest
the grey scale is that of the original in all three
FS is the number of frames in a second
usage: example.py OUT FOLDER STORE FS
writes OUT.pdf and OUT.png"""
import numpy as np
from common import DASHED, GREY, INK, STORE, TWO, main, plt

# pixels from the cell to the edge of the picture
AROUND = 32


def cells(folder):
    # masks and traces of the accepted cells, the trace as s2p_compare.py takes it
    ok = np.load(f"{folder}/iscell.npy")[:, 0] > 0
    stat = np.load(f"{folder}/stat.npy", allow_pickle=True)[ok]
    return stat, np.load(f"{folder}/F.npy")[ok] - .7 * np.load(f"{folder}/Fneu.npy")[ok]


def mask(cell, shape):
    m = np.zeros(shape, bool)
    m[cell["ypix"], cell["xpix"]] = True
    return m


def pick(stat):
    # the lower of the middle two when their number is even, so it is always a real cell
    skew = [c["skew"] for c in stat]
    return int(np.argsort(skew, kind="stable")[(len(skew) - 1) // 2])


def same(cell, stat, shape):
    # number of the cell that overlaps this one most, None under a half
    m = mask(cell, shape)
    overlap = [(m & o).sum() / (m | o).sum() for o in (mask(c, shape) for c in stat)]
    return int(np.argmax(overlap)) if max(overlap, default=0) >= .5 else None


def draw(folder, store, fs):
    names = {"A1": "Original", store: "Decoded store", "A2": "Second recording"}
    colours = {"A1": INK, store: STORE, "A2": GREY}
    movies = {n: np.load(f"{folder}/{n}.npy", mmap_mode="r") for n in names}
    found = {n: cells(f"{folder}/s{n}") for n in names}
    shape = movies["A1"].shape[1:]
    stat, traces = found["A1"]
    chosen = pick(stat)
    frame = int(traces[chosen].argmax())
    y, x = (int(np.clip(round(float(c)), AROUND, max(n - AROUND, AROUND))) for c, n in zip(stat[chosen]["med"], shape))
    crop = slice(y - AROUND, y + AROUND), slice(x - AROUND, x + AROUND)
    grey = np.percentile(movies["A1"][frame][crop], [1, 99.5])
    fig, axes = plt.subplots(3, 2, figsize=(TWO, 3.6), layout="constrained", width_ratios=(1, 4.6), sharex="col", sharey="col")
    for (picture, plot), (name, title) in zip(axes, names.items()):
        stat_n, traces_n = found[name]
        here = chosen if name == "A1" else same(stat[chosen], stat_n, shape)
        picture.imshow(movies[name][frame][crop], cmap="gray", vmin=grey[0], vmax=grey[1], interpolation="nearest", gid=f"frame {name}")
        for i, cell in enumerate(stat_n):
            m = mask(cell, shape)[crop]
            if m.any():
                picture.contour(m, [.5], colors="white", linewidths=1.4 if i == here else .4)
        picture.set(xticks=[], yticks=[])
        picture.spines[:].set_visible(False)
        picture.set_ylabel(title)
        if here is None:
            plot.text(.5, .5, "not found", transform=plot.transAxes, ha="center")
        else:
            plot.plot(np.arange(traces_n.shape[1]) / float(fs), traces_n[here], color=colours[name], lw=.7, gid=f"trace {name}")
            if name != "A1":
                like = np.corrcoef(traces[chosen], traces_n[here])[0, 1]
                plot.set_title(f"correlation with the original {like:.3f}", loc="right", pad=2)
        plot.axvline(frame / float(fs), **DASHED, zorder=0)
        plot.grid(axis="y")
        plot.margins(x=.01)
    axes[1, 1].set_ylabel("Fluorescence of the outlined cell")
    axes[2, 1].set_xlabel("Time (seconds)")
    return fig


if __name__ == "__main__":
    main(draw, __doc__)
