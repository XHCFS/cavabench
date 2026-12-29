"""the nine measures of a new run beside those of the published one, recording by recording
also whether the movies are the same bytes, which they are when the program and the noise are
without the lines of CaImAn in the logs its measures are left out
Suite2p can accept a few other cells on another processor, so small differences are no fault and nothing fails here
usage: compare.py ROOT PUBLISHED SIZE...   PUBLISHED is a folder of results that has the same noise, SIZE is 10, 20, 40 or 80"""
import csv, pathlib, re, sys
from metrics_tsv import KEYS, values

STORED = r"([0-9a-f]{64})  (A1\.npy|N[\d.]+\.nbl|N[\d.]+\.npy)"


def read(root, name, size):
    # {(program, measure): value} of the store in one log
    path = root / f"{name}.log"
    lines = [l for l in path.read_text().splitlines() if l.strip()]
    crashed = {tuple(l.split()[1:]) for l in lines if l.startswith("crash ")}
    if not any(l.startswith("cm ") for l in lines):
        lines.append(f"cm N{size} ")
        crashed.add(("cm", "A1"))
    return values(str(root), name, lines, f"N{size}", str(path), crashed)


def main(root, published, *sizes):
    root, published = pathlib.Path(root), pathlib.Path(published)
    logs = sorted(p.stem for p in root.glob("*.log") if not p.name.endswith(".cm.log"))
    known = {(r["name"], r["file"]): r["sha256"] for r in csv.DictReader(open(published / "sha256.tsv"), delimiter="\t")}
    assert logs, f"no log in {root}"
    unfinished = [n for n in logs if "PIPE_DONE" not in (root / f"{n}.log").read_text()]
    if unfinished:
        sys.exit(f"these runs did not finish, read their logs: {' '.join(unfinished)}")
    for name in logs:
        here = {file: sha for sha, file in re.findall(STORED, (root / f"{name}.log").read_text())}
        other = [f for f in here if (name, f) in known and known[name, f] != here[f]]
        print(name, "movies differ: " + " ".join(other) if other else f"{sum((name, f) in known for f in here)} movies and files are the published ones")
    for size in sizes:
        rows = {(r["file"], r["tool"], r["metric"]): float(r["store"]) for r in csv.DictReader(open(published / f"m_N{size}.tsv"), delimiter="\t")}
        print(f"\n{size} times smaller, here and published\n{'':34s}" + "".join(f"{' '.join(k) if k[0] != 'fm' else 'same masks':>16s}" for k in KEYS))
        for name in logs:
            v = read(root, name, size)
            cells = [(v[k], rows.get((name, *k), float("nan"))) for k in KEYS]
            print(f"{name:34s}" + "".join(f"{a:8.3f}{b:8.3f}" for a, b in cells))


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
