"""every recording is drawn in its lab's row, with the size that the baselines were measured on
usage: test_benchmark.py BASELINES.csv SHAPES.tsv"""
import csv
import pathlib
import sys
from benchmark import draw
from common import lab, table

measured = {pathlib.Path(r["file"]).stem: r for r in csv.DictReader(open(sys.argv[1]))}
rows = table(sys.argv[2])
fig = draw(sys.argv[2])
size, length = ({l.get_gid(): l.get_xdata() for l in ax.lines} for ax in fig.axes[1:])
text = " ".join(t.get_text() for t in fig.axes[0].texts)
used = {}
for file, *shape in rows:
    path = pathlib.Path(file)
    frames, height, width = map(int, shape)
    row = f"{path.parts[0]} {lab(path.stem)}"
    assert height * width in size[row] and frames in length[row], file
    source = measured.pop(path.stem)
    assert source["file"].endswith(f"/{file}") and frames * height * width * 2 == int(source["raw_bytes"]), file
    used.setdefault(row, []).append((height * width, frames))
assert not measured, f"not drawn: {list(measured)}"
for row, values in used.items():
    assert (set(size[row]), set(length[row])) == tuple(map(set, zip(*values))), row
    assert f"{row.split()[1]} ({len(values)})" in text, row
assert used.keys() == size.keys() == length.keys()
print(f"benchmark: {len(rows)} recordings of {len(used)} labs drawn as they are")
