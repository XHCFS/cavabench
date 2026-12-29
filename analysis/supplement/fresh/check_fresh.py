"""every fresh recording is in the table or among those left out, its settings and lists agree with helper2/b2test.tsv"""
import csv, math
D, W = "/home/lab/tmp/e114/", "/home/lab/work/helper2/"
rd = lambda p: list(csv.DictReader(open(p), delimiter="\t"))
src, tab = {r["name"]: r for r in rd(W + "b2test.tsv")}, rd(D + "fresh.tsv")
out = dict(l.rstrip("\n").split("\t") for l in open(D + "left_out.tsv"))
assert not set(out) & {r["name"] for r in tab} and set(out) | {r["name"] for r in tab} == set(src)
held = {}
for i in "0123456":
    held |= {l.split(".npy")[0]: "lab96-b2test" + i for l in open(f"{D}files/b2test{i}.csv") if ".npy," in l}
held |= {l.split(".npy")[0]: "lab96-b2mend0" for l in open(D + "files/b2mend0.csv") if ".npy," in l}
rows = {}
for i in range(5):
    for l in open(f"{D}f{i}.txt"):
        n, fs, tau, every = l.split()
        assert n not in rows and every == "1"
        rows[n] = fs, tau
for r in tab:
    s = src[r["name"]]
    assert held[r["name"]] == r["kernel"] and r["sha256"] == s["sha256"] and r["fs"] == s["frames a second"] and r["dtype"] in ("uint16", "int16")
    cut = r["used"] != r["frames"]
    assert int(r["used"]) * int(r["height"]) * int(r["width"]) <= 2 ** 29 and cut == (math.prod(int(r[k]) for k in ("frames", "height", "width")) > 2 ** 29)
    assert rows.pop(r["name"] + "_cut" * cut + ".npy") == (r["fs"], r["tau"])
assert not rows
print("ok", len(tab), "judged,", sum(r["source"].startswith("*") for r in tab), "with a decay time by the closest version,", sum("two-photon calcium" == r["modality"] for r in tab), "two-photon calcium,", sum("camera" in r["modality"] for r in tab), "camera,", len({s.split("_")[0] for s in (r["name"] for r in tab)}), "data sets,", len({r["lab"] for r in tab}), "labs")
