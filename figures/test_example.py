"""the pictures are the movies' own pixels on one grey scale, the traces are suite2p's
the cell is the one of median skewness, its partners overlap it by half or more
usage: test_example.py, then what example.py reads"""
import sys
import numpy as np
from example import AROUND, draw

folder, store, fs = sys.argv[1:]
fig = draw(*sys.argv[1:])
drawn = {a.get_gid(): a for ax in fig.axes for a in [*ax.images, *ax.lines] if a.get_gid()}


def accepted(name):
    ok = np.flatnonzero(np.load(f"{folder}/s{name}/iscell.npy")[:, 0])
    f, neuropil = (np.load(f"{folder}/s{name}/{k}.npy") for k in ("F", "Fneu"))
    stat = np.load(f"{folder}/s{name}/stat.npy", allow_pickle=True)
    return [({*zip(stat[i]["ypix"].tolist(), stat[i]["xpix"].tolist())}, f[i] - .7 * neuropil[i], stat[i]) for i in ok]


original = accepted("A1")
trace = drawn["trace A1"].get_ydata()
(pixels, _, cell), = [c for c in original if np.array_equal(c[1], trace)]
below = sum(c[2]["skew"] < cell["skew"] for c in original)
above = sum(c[2]["skew"] > cell["skew"] for c in original)
assert 0 <= above - below <= 1, (below, above)
frame, greys = int(trace.argmax()), set()
for name in "A1", store, "A2":
    picture = drawn[f"frame {name}"]
    shown = np.asarray(picture.get_array())
    movie = np.load(f"{folder}/{name}.npy", mmap_mode="r")
    y, x = (min(max(round(float(c)), AROUND), max(n - AROUND, AROUND)) for c, n in zip(cell["med"], movie.shape[1:]))
    assert np.array_equal(shown, movie[frame, y - AROUND:y + AROUND, x - AROUND:x + AROUND]), name
    greys.add(picture.get_clim())
    overlaps = [(len(pixels & c[0]) / len(pixels | c[0]), i) for i, c in enumerate(accepted(name))]
    best, i = max(overlaps, default=(0, None))
    if best < .5:
        assert f"trace {name}" not in drawn, name
        print(f"example: {name} does not have the cell")
        continue
    line = drawn[f"trace {name}"]
    assert np.array_equal(line.get_ydata(), accepted(name)[i][1]), name
    assert np.allclose(line.get_xdata() * float(fs), np.arange(len(trace)))
    print(f"example: {name} frame {frame}, overlap {best:.2f}, correlation {np.corrcoef(trace, line.get_ydata())[0, 1]:.4f}")
assert len(greys) == 1, greys
print(f"example: skewness {cell['skew']:.3f}, {below} cells below and {above} above")
