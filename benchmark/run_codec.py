"""stands in for the program that the frozen scripts call, and runs the codec in ENC and DEC
IN.npy OUT SIZE   ENC, and the file has to be SIZE times smaller
IN.npy OUT        ENC when a codec is measured as lossless, else the paper's own exact copy
-d IN OUT.npy     DEC, or the exact copy's way back
-c A.npy B.npy    prints whether both hold the same values, types and shapes
usage: run_codec.py, then one of these"""
import os, shlex, subprocess, sys
import numpy as np


def run(template, src, dst, size=""):
    for k, v in ("{in}", shlex.quote(src)), ("{out}", shlex.quote(dst)), ("{size}", size):
        template = template.replace(k, v)
    # a codec that reads the standard input would take the list of recordings
    if code := subprocess.run(template, shell=True, stdin=subprocess.DEVNULL).returncode:
        sys.exit(code)


def main(*a):
    if a[0] == "-c":
        x, y = (np.load(p, mmap_mode="r") for p in a[1:])
        print(x.dtype == y.dtype and x.shape == y.shape and all(np.array_equal(x[t:t + 50], y[t:t + 50]) for t in range(0, len(x), 50)))
        return
    # the scripts name their exact copy A1.nbc
    if any(p.endswith(".nbc") for p in a):
        sys.exit(subprocess.run([os.environ["SCRIPTS"] + "/lossless", *a]).returncode)
    if a[0] != "-d":
        return run(os.environ["ENC"], a[0], a[1], *a[2:])
    run(os.environ["DEC"], a[1], a[2])
    # with loss only the frozen scripts call it, in the folder that has the original as A1.npy
    if "SCRIPTS" in os.environ:
        x, y = (np.load(p, mmap_mode="r") for p in ("A1.npy", a[2]))
        if (x.dtype, x.shape) != (y.dtype, y.shape):
            sys.exit(f"the decoded movie is {y.dtype} {y.shape}, the original {x.dtype} {x.shape}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
