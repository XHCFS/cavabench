"""the leaderboard: every codec measured on the 40 test recordings, as a table for the README, those that meet the nine measures first
a lossless codec has a row in results/baselines.csv or results/lossless_test.csv, or a table lossless.csv in a folder of its own in results/codecs
a lossy codec has a folder with m_N*.tsv and r_N*.tsv, read by the fair rule as look.py reads them
it is read on halves, copies of the recordings with twice the noise, and r_N*.tsv has the sizes of their files
s_N*.tsv beside them has the sizes of the recordings themselves where somebody measured them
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
# a codec that is not here goes by the name of its folder
# the zarr2_blosc rows of results/baselines.csv were written before baselines.py took typed samples
NAMES = {"zarr2_blosc": "Blosc, LZ4 (historical byte input)", "zarr2_blosc_bytes": "Blosc, LZ4 (historical byte input)", "zarr3_zstd0": "Zarr 3 default (zstd)", "gzip9": "gzip -9", "zstd19": "zstd -19",
         "zstd22long": "zstd -22, long window", "ffv1": "FFV1", "x265": "x265, lossless", "jxl": "JPEG XL, effort 7"}
LOSSY = {"anscombe-blosc": "Anscombe codec, Blosc (dj-photon-codecs)", "anscombe-zstd": "Anscombe codec, zstd (atlab)",
         "half-noise-steps": "steps of half the noise, zstd", "x265": "x265", "x265-anscombe": "x265 on the Anscombe transform"}
TEST = {r["name"].split("/")[-1] for r in csv.DictReader(open(ROOT / "benchmark/recordings.tsv"), delimiter="\t") if r["half"] == "test"}


def lossless():
    # {codec: {recording: (raw bytes, bytes, came back exactly)}}
    out = {}
    for r in csv.DictReader(open(R / "baselines.csv")):
        if "/test/" in r["file"]:
            out.setdefault(NAMES[r["codec"]], {})[pathlib.Path(r["file"]).stem] = int(r["raw_bytes"]), int(r["comp_bytes"]), r["roundtrip_ok"] == "True"
    with (R / "blosc.tsv").open() as typed:
        out["Blosc, LZ4 (16-bit shuffle)"] = {
            pathlib.Path(r["file"]).stem: (int(r["raw_bytes"]), int(r["typed_bytes"]), r["exact"] == "1")
            for r in csv.DictReader(typed, delimiter="\t")
        }
    for name, path in ("secondtake, lossless", R / "lossless_test.csv"), *((p.parent.name, p) for p in sorted(R.glob("codecs/*/lossless.csv"))):
        out[name] = {r["file"]: (int(r["raw_bytes"]), int(r["comp_bytes"]), r["exact"] == "True") for r in csv.DictReader(open(path))}
    return out


def lossy():
    # name, metrics and ratios
    yield "first store, cells only (not a file format), first noise", R / "historical/first/m.tsv", R / "historical/first/r_full.tsv"
    # 40 times failed with the first noise and was not run again
    yield "secondtake at 40 times, first noise", R / "historical/look/m_N40.tsv", R / "historical/look/r_N40.tsv"
    # pmd is a supplement reading, not a leaderboard codec
    for m in *sorted(R.glob("look_corrected/m_N*.tsv")), *(m for m in sorted(R.glob("codecs/*/m_N*.tsv")) if m.parent.name != "pmd"):
        name = "secondtake" if m.parent.name == "look_corrected" else LOSSY.get(m.parent.name, m.parent.name)
        yield name + (f" at {m.stem[3:]} times" if m.stem != "m_N1" else ""), m, m.with_name(m.name.replace("m_", "r_"))


def size(ratios):
    mid, low, high = boot(np.array(ratios))
    return f"{mid:.2f} ({low:.2f} to {high:.2f})" + (f", {len(ratios)} of {len(TEST)}" if len(ratios) < len(TEST) else "")


def rows():
    # name, size on the recordings, size on the halves, measures, verdict, and what the rows are sorted by
    for name, files in lossless().items():
        assert files.keys() == TEST, f"{name} is not measured on the 40 test recordings"
        exact = [raw / size for raw, size, ok in files.values() if ok]
        all_exact = len(exact) == len(files)
        yield name, size(exact), "", "", "exact" if all_exact else "not exact", (1 if all_exact else 3, -np.median(exact))
    for name, m, r in lossy():
        found, whole = {x[0]: float(x[1]) for x in table(r)}, m.with_name("s" + m.name[1:])
        assert found.keys() == TEST, f"{name} is not measured on the 40 test recordings"
        assert not whole.exists() or {x[0] for x in table(whole)} <= TEST, whole
        held, mid = sum(x[-1] for x in gate(m, r)[0].values()), np.median(list(found.values()))
        result = "passes" if verdict(m, r) else "meets the nine" if verdict(m, r, size=False) else "fails"
        yield (name, size([float(x[1]) for x in table(whole)]) if whole.exists() else "not measured", size(list(found.values())),
               f"{held} of 9", result, (2 if result == "fails" else 0, -mid))


def text():
    lines = ["| Codec | Size on the recordings | Size on the halves | Measures held | Verdict |", "|---|---|---|---|---|"]
    lines += [f"| {' | '.join(row[:5])} |" for row in sorted(rows(), key=lambda x: x[5])]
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
