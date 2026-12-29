"""settings of the fresh recordings for the one reading of cycle 113, from their metadata alone
usage: fresh.py   writes fresh.tsv, left_out.tsv and the lists f*.txt of kag.py beside this file"""
import csv, os

HERE = os.path.dirname(os.path.abspath(__file__))
W = "/home/lab/work/helper2/"
# indicator as the list names it: (decay time, where it comes from), a mark * says that the version is not stated
MOUSE8 = "Zhang et al. 2023 Nature, half decay in mouse V1 "
TAU = {
    "GCaMP6f": (0.7, "Suite2p's documentation"), "GCaMP6s": (1.25, "Suite2p's documentation"), "GCaMP6s by the file": (1.25, "Suite2p's documentation"),
    "GCaMP7f": (0.1587, "helper/testpar87.md, the value of the test half"),
    "GCaMP8s": (0.2885, MOUSE8 + "200 ms"), "GCaMP8m": (0.1212, MOUSE8 + "84 ms, the value of the test half"),
    "GCaMP8, version not stated": (0.1212, "* as GCaMP8m"),
    "jRGECO1a": (0.5627, "Dana et al. 2016 eLife, half decay in mouse V1 390 ms"),
    "jGCaMP8s by the session name, the file says jRGECO1a": (0.2885, MOUSE8 + "200 ms, the data set's text has GCaMP8s mice"),
    "red astrocytic calcium indicator, name not stated": (0.5627, "* as jRGECO1a"),
    "GCaMP, version not stated": (1.0, "* the value of the validation half for a version that is not stated"),
    "nuclear GCaMP, version not stated": (1.0, "* the value of the validation half for a version that is not stated"),
    "not stated": (1.0, "* the value of the validation half for a version that is not stated"),
}
TAU |= eval(open(HERE + "/papers.txt").read())
NO_ACTIVITY = ("acetylcholine", "dopamine", "zinc", "luciferase")
# the largest movie of the first look and of the validation half has 2^28 values, twice that still fits CaImAn's time and memory
MOST = 2 ** 29


def modality(r):
    m, i = r["microscope"], r["indicator"]
    kind = "voltage" if "voltage" in i else "calcium"
    if m.startswith("two-photon"):
        return "two-photon " + kind
    if "confocal" in m:
        return "confocal " + kind
    return ("light-sheet camera " if m.startswith("light-sheet") else "camera ") + kind


def why_not(r):
    if r["dtype"] == "uint8":
        return "counts in 8 bits"
    if any(x in r["indicator"] for x in NO_ACTIVITY):
        return "the sensor does not report activity: " + r["indicator"]
    if r["frames a second"] == "not stated":
        return "no frame rate stated"


if __name__ == "__main__":
    where = dict(l.split() for l in open(W + "b2test_where.tsv"))
    keep, out = [], []
    for r in csv.DictReader(open(W + "b2test.tsv"), delimiter="\t"):
        n = r["name"]
        if why_not(r):
            out.append((n, why_not(r)))
            continue
        ind = "jRCaMP1b by the data set's text" if n == "d001172_grabAM05_red" else r["indicator"]
        t, hw = int(r["frames"]), int(r["height"]) * int(r["width"])
        cut = min(t, MOST // hw)
        assert 0 < float(r["frames a second"]) < 2000 and cut >= 100
        keep.append(dict(name=n, kernel=where[n], sha256=r["sha256"], frames=t, used=cut, height=r["height"], width=r["width"], dtype=r["dtype"], fs=r["frames a second"],
                         indicator=ind, tau=TAU[ind][0], source=TAU[ind][1], modality=modality(r), species=r["species"], lab=r["lab"]))
    with open(HERE + "/fresh.tsv", "w") as f:
        w = csv.DictWriter(f, keep[0], delimiter="\t", lineterminator="\n")
        w.writeheader(); w.writerows(keep)
    with open(HERE + "/left_out.tsv", "w") as f:
        f.writelines(f"{n}\t{w}\n" for n, w in out)
    assert len(keep) + len(out) == len(where) and len({k["name"] for k in keep}) == len(keep)
    # five kernels of about the same number of values
    lists = [[] for _ in range(5)]
    size = lambda k: k["used"] * int(k["height"]) * int(k["width"])
    for k in sorted(keep, key=size, reverse=True):
        min(lists, key=lambda l: sum(map(size, l))).append(k)
    for i, l in enumerate(lists):
        with open(f"{HERE}/f{i}.txt", "w") as f:
            f.writelines(f"{k['name']}{'_cut' if k['used'] < k['frames'] else ''}.npy {k['fs']} {k['tau']} 1\n" for k in l)
        print(f"f{i}: {len(l)} recordings, {sum(map(size, l)) / 2 ** 28:.1f} times 512 x 512 x 1024")
    print(len(keep), "kept", len(out), "left out")
