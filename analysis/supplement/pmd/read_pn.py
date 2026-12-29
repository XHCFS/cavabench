"""PMD and Necoda under the fair rule, by the rule in JOURNAL.md c112, 22:08
30, 31 = PMD as published and at 20 times, 40, 41 = Necoda as published and as near to 20 times as it gets
32, 42 = 30 and 40 with the noise they took out drawn again, our addition
NAMES has one recording a line, a recording without a movie of a codec is named and left out of it, more than four missing is not judged
usage: read_pn.py ROOT NAMES NUMBER..."""
import os, re, subprocess, sys, tempfile
import numpy as np
sys.dont_write_bytecode = True
sys.path[:0] = ["/home/lab/tmp/e110/read"]
from read_bl2 import P, boot, nine, number, size, table

STORES = {"30": "PMD, its defaults", "31": "PMD, 20 times", "32": "PMD, its defaults, noise drawn again",
          "40": "Necoda, its README's command", "41": "Necoda, near 20 times", "42": "Necoda, its README's command, noise drawn again"}
# the groups the rule of the look fixed, d001559 is in neither
GROUPS = {"the 31 two-photon recordings": ("d000168", "d000454", "d000727", "sub-"), "the 7 camera recordings": ("z8176722",)}


def main(root, names, stores):
    logs = {n: open(f"{root}/{n}.log").read() for n in names}
    assert all("PIPE_DONE" in s for s in logs.values()), [n for n in names if "PIPE_DONE" not in logs[n]]
    held = {}
    with tempfile.TemporaryDirectory() as d:
        # metrics_tsv.py reads a store smaller than its number as the exact movie, so every number goes below any size
        for n in names:
            os.symlink(os.path.realpath(f"{root}/{n}"), f"{d}/{n}")
            # a size without a number is a codec without a movie of this recording
            log = re.sub(r"^ratio N\S+ *\n", "", logs[n], flags=re.M)
            open(f"{d}/{n}.log", "w").write(re.sub(r"^((?:ratio|s2p|cm|fm|noise|truth|crash \w+) N)([34][012])(?=\s)", r"\g<1>0.\2", log, flags=re.M))
        for r in stores:
            have = [n for n in names if re.search(rf"^ratio N{r} [\d.]+$", logs[n], re.M)]
            print(f"\n{STORES[r]} ({r}), {len(have)} of {len(names)} recordings", "missing: " + " ".join(n for n in names if n not in have) if len(have) < len(names) else "")
            if len(names) - len(have) > 4 or not have:
                print("  more than four are missing or all, not judged")
                continue
            open(d + "/have.txt", "w").write("\n".join(have) + "\n")
            subprocess.run([sys.executable, "-B", P + "/metrics_tsv.py", d, d + "/have.txt", f"{root}/m_{r}.tsv", f"{root}/r_{r}.tsv", "N0." + r], check=True)
            rows = [l.split("\t") for l in open(f"{root}/r_{r}.tsv").read().splitlines()[1:]]
            assert all(x[2] == "N0." + r for x in rows), "a store was read as the exact movie"
            t = table(f"{root}/m_{r}.tsv")
            size("size as counted", np.array([float(x[1]) for x in rows]))
            held[r] = nine(t, have)
            truth = np.array([float(m) for n in have for m in re.findall(rf"^truth N{r} .*?\btruth median=(\S+)", logs[n], re.M)])
            truth = truth[~np.isnan(truth)]
            if len(truth):
                print("  noise of the traces against the truth, the original's own being 1: median %.3f [%.3f, %.3f]" % boot(truth), len(truth), "files")
            for what, start in GROUPS.items():
                some = [n for n in have if n.startswith(start)]
                if len(some) > 4:
                    print(" ", what + ", beside the verdict")
                    nine(t, some)
    print("\nmeasures held of nine:", held)
    return held


if __name__ == "__main__":
    main(sys.argv[1], open(sys.argv[2]).read().split(), sys.argv[3:])
