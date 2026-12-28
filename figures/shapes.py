"""how long every recording is and how large its frames are, the table that benchmark.py draws
read from the headers of the files, no sample is read
FOLDER holds test/ and dev/
usage: shapes.py FOLDER > shapes.tsv"""
import pathlib
import sys
import numpy as np

folder = pathlib.Path(sys.argv[1])
print("file", "frames", "height", "width", sep="\t")
for path in sorted(folder.rglob("*.npy")):
    print(path.relative_to(folder), *np.load(path, mmap_mode="r").shape, sep="\t")
