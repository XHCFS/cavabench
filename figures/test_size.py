"""medians, intervals, limits, sizes and open circles equal what gate3b.py prints for each size
usage: test_size.py FOLDER"""
import sys
import numpy as np
from common import gate
from size import RUNGS, draw

folder = sys.argv[1]
fig = draw(folder)
panels = {ax.get_gid(): ax for ax in fig.axes if ax.get_gid()}
for i, rung in enumerate(RUNGS):
    printed, size, _ = gate(f"{folder}/m_{rung}.tsv", f"{folder}/r_{rung}.tsv")
    assert printed.keys() == panels.keys() and len(printed) == 9, printed
    for name, (_, *numbers, passes) in printed.items():
        line, _, (bars,) = panels[name].containers[0]
        (x, mid), (_, (low, high)) = line.get_xydata()[i], bars.get_segments()[i].T
        drawn = mid, low, high, panels[name].lines[0].get_ydata()[0]
        assert np.allclose(drawn, numbers, rtol=0, atol=5.1e-5), (rung, name, drawn, numbers)
        assert abs(x - size) < 5.1e-3, (rung, name, x, size)
        bottom, top = panels[name].get_ylim()
        assert bottom < min(drawn) and max(drawn) < top, (rung, name, "outside the panel")
        opened = next(l for l in panels[name].lines if l.get_gid() == "fails").get_xdata()
        assert (x in opened) != passes, (rung, name)
        print(f"size: {rung} {name:11} {mid:+.4f} [{low:+.4f}, {high:+.4f}] {'passes' if passes else 'fails'}")
