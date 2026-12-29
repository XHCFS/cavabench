"""what can be checked of the benchmark without a recording
the tables name the same recordings as the frozen checksums, a codec goes through run_codec.py and add_codec.sh and comes out right
and run.sh runs again what has to run again"""
import csv, os, pathlib, re, shutil, subprocess, sys, tempfile
import numpy as np
from fetch import HALVES, HERE, checksums, recordings

ROOT = HERE.parent
rows = recordings()
assert [len(recordings(h)) for h in HALVES] == [8, 40, 19]
for h in HALVES:
    assert {r["name"] + ".npy" for r in recordings(h)} == checksums(h).keys(), h
shapes = {l.split()[0]: l.split()[1:] for l in open(ROOT / "results/shapes.tsv")}
bib = set(re.findall(r"@\w+\{([^,]+),", (HERE / "datasets.bib").read_text()))
for r in rows:
    if r["half"] != "validation":
        assert shapes[f"{r['half']}/{r['name']}.npy"] == [r[k] for k in ("frames", "height", "width")], r["name"]
    assert r["dataset"] in bib and float(r["fs"]) > 0 and float(r["tau"]) > 0 and r["dtype"] in ("int16", "uint16"), r["name"]
for table, names in ("noise_fit.tsv", {r["name"] for r in rows}), ("historical/look/sha256.tsv", {r["name"].split("/")[-1] for r in recordings("test")}), ("historical/choice/sha256.tsv", {r["name"] for r in recordings("validation")}):
    assert {r["name"] for r in csv.DictReader(open(ROOT / "results" / table), delimiter="\t")} == names, table
print("67 recordings, their checksums, shapes, sources and settings agree")

# gzip as a codec of somebody else, once right, once with a value lost, and once reading the standard input
name = "d000625_tg19"
names = [r["name"] for r in recordings("dev", name)]
with tempfile.TemporaryDirectory() as d:
    for n in names:
        movie = pathlib.Path(d, "dev", f"{n}.npy")
        movie.parent.mkdir(exist_ok=True)
        np.save(movie, np.random.default_rng(0).poisson(5, (60, 9, 7)).astype(np.uint16))
    lose = f"{sys.executable} -c 'import sys, numpy as np; x = np.load(sys.argv[1]); x[59, 8, 6] += 1; np.save(sys.argv[2], x)' {{out}} {{out}}"
    right = "gzip -dc {in} > {out}"
    for dec, exact in (right, "True"), (f"{right} && {lose}", "False"), (f"cat > /dev/null; {right}", "True"):
        env = {**os.environ, "HALF": "dev", "ONLY": name, "RUNS": d + "/runs", "PY": sys.executable}
        subprocess.run([HERE / "add_codec.sh", "test-gzip", d, "lossless", "gzip -c {in} > {out}", dec], env=env, check=True, stdout=subprocess.DEVNULL)
        got = pathlib.Path(d, "runs/test-gzip/lossless.csv").read_text().splitlines()[1:]
        assert [l.split(",")[0] for l in got] == names and all(l.endswith(exact) for l in got), got

    # run.sh with a made-up test_batch.sh: the first recording crashes at first, the second is fine, the third always fails
    fake, root = pathlib.Path(d, "scripts"), pathlib.Path(d, "root")
    fake.mkdir()
    batch = fake / "test_batch.sh"
    batch.write_text(f"""#!/bin/bash
n=$(basename "$1" .npy); mkdir "$2/$n"; touch "$2/$n/A1.npy"; echo "$n" >> "$2/ran"
case $n in
  {names[0]}) [ -e "$2/first/$n.log" ] || crash='crash s2p A2';;
  {names[2]}) exit 1;;
esac
printf '%s\\n' "$crash" 'ratio N20 20.1' ${{CM_PY:+'cm N20 cells'}} PIPE_DONE > "$2/$n.log"
""")
    batch.chmod(0o755)

    def run(**more):
        (root / "ran").unlink(missing_ok=True)
        env = {k: v for k, v in os.environ.items() if k not in ("CM_PY", "RUNGS", "NOISE")}
        env |= {"PY": sys.executable, "SCRIPTS": str(fake), **more}
        code = subprocess.run([ROOT / "analysis/run.sh", d, "dev", root, name], env=env, stdout=subprocess.DEVNULL).returncode
        return code, [names.index(n) for n in (root / "ran").read_text().split()] if (root / "ran").exists() else []

    assert run() == (1, [0, 0, 1, 2])
    assert (root / "rerun.txt").read_text().split() == names[:1] and (root / "first" / names[0]).is_dir()
    assert not (root / names[2] / "A1.npy").exists()
    # what is finished stays, until CaImAn is asked for too
    assert run() == (1, [2])
    # a fresh start may crash and run once more again, and a finished recording needs no movie
    shutil.rmtree(root / "first")
    assert run(CM_PY=sys.executable) == (1, [0, 0, 1, 2])
    assert (root / "rerun.txt").read_text().split() == names[:1]
    # a second run that was stopped is still the second, also when it crashes again
    shutil.rmtree(root / "first")
    (root / f"{names[0]}.log").write_text("stopped\n")
    assert run(EVERY="2") == (1, [0, 2])
    pathlib.Path(d, "dev", f"{names[0]}.npy").unlink()
    assert run() == (1, [2])
    # one folder never mixes the two noises, and the corrected files take the place of the frozen ones
    assert run(NOISE="first") == (1, [])
    # runs from before the choice have the first noise
    (root / "noise").unlink()
    assert run() == (1, [])
    # its movie is gone, so run.sh stops as soon as the scripts are chosen
    for noise in "corrected", "first":
        env = {k: v for k, v in os.environ.items() if k not in ("CM_PY", "RUNGS", "SCRIPTS")} | {"PY": sys.executable, "NOISE": noise}
        folder = pathlib.Path(d, noise)
        subprocess.run([ROOT / "analysis/run.sh", d, "dev", folder, names[0]], env=env, stdout=subprocess.DEVNULL)
        assert (folder / "noise").read_text() == noise + "\n"
        for f in "twin_noise.py", "pipe.sh", "gate3b.py":
            old = noise == "first" and f != "gate3b.py"
            source = ROOT / "analysis" / ("historical" if old else "") / f
            assert (folder / "scripts" / f).read_bytes() == source.read_bytes(), f
assert not (ROOT / "results/codecs/test-gzip").exists()
print("a lossless codec is measured, one that changes a single value is noticed, and a crash is run once more")
