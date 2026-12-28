"""every pair drawn is the one in the file, and the grey bands lie on the recordings that were cut off
usage: test_disagree.py, then what disagree.py reads"""
import math
import sys
from common import lab, table
from disagree import STRICT, draw

fig = draw(*sys.argv[1:])
cut, compared, place = set(open(sys.argv[2]).read().split()), 0, {}
for ax in fig.axes:
    tool, metric = ax.get_gid().split()
    drawn = {line.get_gid(): line.get_xydata()[0] for line in ax.lines if line.get_gid()}
    assert STRICT[metric] in [line.get_ydata()[0] for line in ax.lines if not line.get_gid()]
    rows = [r for r in table(sys.argv[1]) if r[1:3] == [tool, metric]]
    assert len(drawn) == 2 * len(rows)
    bands = [(p.get_x(), p.get_x() + p.get_width()) for p in ax.patches]
    assert len(bands) == len(cut)
    for name, *_, own, other in rows:
        for mark, value in ("own", own), ("other", other):
            x, y = drawn[f"{mark} {name}"]
            assert y == float(value) or math.isnan(y) and math.isnan(float(value)), (tool, metric, name)
            assert place.setdefault(name, x) == x, name
            assert any(a < x < b for a, b in bands) == (name in cut), name
            compared += 1
names = sorted(place, key=place.get)
assert len(set(place.values())) == len(names)
labs = [lab(n) for n in names]
assert sum(a != b for a, b in zip(labs, labs[1:])) == len(set(labs)) - 1, "a lab is split"
print(f"disagree: {compared} values equal the file's")
