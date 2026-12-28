"""the leaderboard: every codec measured on the 40 test recordings, best first, as a table for the README
a lossless codec has a row in results/baselines.csv or results/lossless_test.csv, or a table lossless.csv in a folder of its own in results/codecs
a lossy codec has a folder with m_N*.tsv and r_N*.tsv, read by the fair rule as look.py reads them
size is the median over recordings with its 95% interval, both from gate3b.py
a lossless codec that did not return a recording bit for bit loses its place, its size is over the others
usage: leaderboard.py          prints the table
       leaderboard.py README   puts it between the two marks of that file
       leaderboard.py README --check   fails when the table in the file is another one"""
import csv, pathlib, re, sys
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "figures"))
from common import boot, gate, table, verdict

R = ROOT / "results"
START, END = "<!-- leaderboard -->", "<!-- end of leaderboard -->"
NAMES = {"zarr2_blosc": "Zarr 2 default (Blosc, LZ4)", "zarr3_zstd0": "Zarr 3 default (zstd)", "gzip9": "gzip -9", "zstd19": "zstd -19",
         "zstd22long": "zstd -22, long window", "ffv1": "FFV1", "x265": "x265, lossless", "jxl": "JPEG XL, effort 7"}
TEST = {r["name"].split("/")[-1] for r in csv.DictReader(open(ROOT / "benchmark/recordings.tsv"), delimiter="\t") if r["half"] == "test"}


def lossless():
    # {codec: {recording: (raw bytes, bytes, came back exactly)}}
    out = {}
    for r in csv.DictReader(open(R / "baselines.csv")):
        if "/test/" in r["file"]:
            out.setdefault(NAMES[r["codec"]], {})[pathlib.Path(r["file"]).stem] = int(r["raw_bytes"]), int(r["comp_bytes"]), r["roundtrip_ok"] == "True"
    for name, path in ("secondtake, lossless", R / "lossless_test.csv"), *((p.parent.name, p) for p in sorted(R.glob("codecs/*/lossless.csv"))):
        out[name] = {r["file"]: (int(r["raw_bytes"]), int(r["comp_bytes"]), r["exact"] == "True") for r in csv.DictReader(open(path))}
    return out


def lossy():
    # name, metrics and ratios
    yield "first store, cells only (not a file format)", R / "first/m.tsv", R / "first/r_full.tsv"
    for m in sorted(R.glob("look/m_N*.tsv")):
        yield f"secondtake at {m.stem[3:]} times", m, m.with_name(m.name.replace("m_", "r_"))
    for m in sorted(R.glob("codecs/*/m_N*.tsv")):
        yield m.parent.name + (f" at {m.stem[3:]} times" if m.stem != "m_N1" else ""), m, m.with_name(m.name.replace("m_", "r_"))


def rows():
    for name, files in lossless().items():
        assert files.keys() == TEST, f"{name} is not measured on the 40 test recordings"
        exact = [raw / size for raw, size, ok in files.values() if ok]
        yield name, *boot(np.array(exact)), f"{len(exact)} of {len(files)} bit for bit", "exact" if len(exact) == len(files) else "not exact"
    for name, m, r in lossy():
        assert {x[0] for x in table(r)} == TEST, f"{name} is not measured on the 40 test recordings"
        measures, _, _ = gate(m, r)
        size = boot(np.array([float(x[1]) for x in table(r)]))
        held = sum(x[-1] for x in measures.values())
        # the tenth condition is a median of at least 20 times
        held += size[0] >= 20
        yield name, *size, f"{held} of 10 conditions", "passes" if held == 10 and verdict(m, r) else "fails"


def text():
    lines = ["| Codec | Times smaller than raw | 95% interval | Checked | Verdict |", "|---|---:|---|---|---|"]
    order = {"passes": 0, "exact": 1, "fails": 2, "not exact": 3}
    for name, mid, low, high, checked, result in sorted(rows(), key=lambda x: (order[x[-1]], -x[1])):
        lines.append(f"| {name} | {mid:.2f} | {low:.2f} to {high:.2f} | {checked} | {result} |")
    return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) > 3 or sys.argv[2:] not in ([], ["--check"]):
        sys.exit(__doc__)
    if len(sys.argv) == 1:
        print(text())
        sys.exit()
    path = pathlib.Path(sys.argv[1])
    old = path.read_text()
    assert old.count(START) == old.count(END) == 1, f"{path} needs the marks {START} and {END} once"
    new = re.sub(re.escape(START) + ".*" + re.escape(END), lambda _: f"{START}\n{text()}\n{END}", old, flags=re.S)
    if sys.argv[2:]:
        sys.exit(f"the leaderboard in {path} is not that of the tables, run make leaderboard" if new != old else 0)
    path.write_text(new)
