"""gain, dark level and noise floors of every recording with noise_fit.py, beside the published ones
usage: noise.py DATA OUT.tsv PUBLISHED.tsv"""
import csv, pathlib, subprocess, sys
from fetch import recordings

if len(sys.argv) != 4:
    sys.exit(__doc__)
data, out, published = map(pathlib.Path, sys.argv[1:])
old = {r["name"]: r for r in csv.DictReader(open(published), delimiter="\t")}
columns = list(next(iter(old.values())))
rows = []
for r in recordings():
    fit = pathlib.Path(__file__).resolve().parent.parent / "analysis/noise_fit.py"
    # blocks of 50 frames keep the largest recording under 1 GB
    line = subprocess.run([sys.executable, fit, data / r["half"] / f"{r['name']}.npy", "50"], capture_output=True, text=True, check=True).stdout
    v = {"half": r["half"], "name": r["name"], **dict(p.split("=") for p in line.split()[1:] if "=" in p)}
    rows.append([v[c] for c in columns])
    print(r["name"], "as published" if rows[-1] == [old[r["name"]][c] for c in columns] else f"differs: {rows[-1]}", flush=True)
out.write_text("".join("\t".join(r) + "\n" for r in [columns, *rows]))
