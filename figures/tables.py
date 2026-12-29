"""the rows of the paper's tables from the result tables, as LaTeX prints them
the medians, intervals and limits are those of gate3b.py
Supplementary rows also use the original experiment logs and number audit.
usage: tables.py RESULTS [tab:LABEL]"""
import collections, pathlib, sys
import numpy as np
from common import FLOOR, boot, gaps, measures, table

import supplement_rows as supp

ROWS = [(p, t, m) for t, p in (("cm", "CaImAn"), ("s2p", "Suite2p")) for m in ("matched", "new", "corr", "f1")] + [("Same masks", "fm", "fm")]
WORDS = {"matched": "cells found again", "new": "new cells", "corr": "trace correlation", "f1": "event F1", "fm": "trace correlation"}
TUNING = [("Allen, mouse, calcium", "d000728_509522931"), ("Shen, mouse, calcium", "d001430_m001_obj-43j6c1"),
          ("Shen, other file", "d001430_m001_ophys"), ("Macaque, calcium", "d000347_132_003200"), ("Fly, voltage", "d000566_fly01")]
LABS = {"d000168": r"Mouse, calcium \citep{dandi000168}", "sub-sub": r"Fly, calcium \citep{dandi001565}",
        "d000727": r"Fly, calcium \citep{dandi000727}", "d000454": r"Mouse, adaptive optics \citep{dandi000454}",
        "d001559": r"Mouse, cortex \citep{dandi001559}", "z8176722_q6a": r"Camera, paQuasAr6a \citep{zenodo8176722}",
        "z8176722_som": r"Camera, SomArchon \citep{zenodo8176722}"}


def number(x, digits=3):
    # a minus sign needs math mode, and nothing is printed as minus zero
    text = f"{x:.{digits}f}"
    return f"${text}$" if text.startswith("-") and float(text) else text.lstrip("-")


def sizes(path):
    return {r[0]: float(r[1]) for r in table(path)}


def first(folder):
    found, size = gaps(folder / "m.tsv"), boot(np.array(list(sizes(folder / "r_full.tsv").values())))
    for program, tool, metric in ROWS:
        v = np.array(list(found[tool, metric].values()))
        mid, low, high = boot(v)
        yield [program, WORDS[metric], len(v), number(mid), f"{number(low)} to {number(high)}", number(FLOOR[metric]).replace("0$", "$"),
               "pass" if low >= FLOOR[metric] else "fail"]
    yield ["", "times smaller than raw", 40, *[f"{size[0]:.1f}", f"{size[1]:.1f} to {size[2]:.1f}"], 20, "pass" if size[0] >= 20 else "fail"]


def second(*columns):
    # each column is a folder and the ending of its files
    found = [gaps(folder / f"m_{n}.tsv") for folder, n in columns]
    for program, tool, metric in ROWS:
        cells = []
        for f in found:
            mid, low, high = boot(np.array(list(f[tool, metric].values())))
            cells.append(f"{number(mid)} ({number(low)} to {number(high)})" + "*" * int(low < FLOOR[metric]))
        yield [program, WORDS[metric], len(found[0][tool, metric]), *cells, number(FLOOR[metric]).replace("0$", "$")]
    size = [np.median(list(sizes(folder / f"r_{n}.tsv").values())) for folder, n in columns]
    yield ["", "times smaller than raw", len(sizes(columns[0][0] / f"r_{columns[0][1]}.tsv")), *(f"{s:.2f}" for s in size), ""]


def labs(folder):
    size, cut = sizes(folder / "r_full.tsv"), (folder / "clipped_halves.txt").read_text().split()
    again = {(r[0], r[1]): tuple(map(float, r[3:])) for r in measures(folder / "m.tsv") if r[2] == "matched"}
    for prefix, title in LABS.items():
        names = [n for n in size if n.startswith(prefix)]
        s = [size[n] for n in names]
        row = [title, len(names), sum(n in cut for n in names), f"{np.median(s):.1f}", f"{min(s):.1f} to {max(s):.1f}" if len(s) > 1 else "--"]
        for tool in "s2p", "cm":
            v = np.array([again[n, tool] for n in names if not np.isnan(again[n, tool]).any()])
            row += [len(v), *([f"{np.median(v[:, 0]):.2f}", f"{np.median(v[:, 1:].mean(1)):.2f}"] if len(v) else ["--", "--"])]
        yield row


def tuning(folder):
    v = collections.defaultdict(dict)
    for name, tool, metric, a, b in table(folder / "second_corrected.tsv"):
        v[name][tool, metric] = f"{a}, {b}" if metric == "cells" else ", ".join("--" if x == "nan" else f"{float(x):.2f}" for x in (a, b))
    for title, name in TUNING:
        yield [title, *(v[name][t, m] for t in ("s2p", "cm") for m in ("cells", "matched", "new")), v[name]["fm", "fm"]]


def rows(results):
    r = pathlib.Path(results)
    labels = [(i, (p, WORDS[m])) for i, (p, _, m) in zip((0,1,2,3,5,6,7,8,4), ROWS[4:8]+ROWS[:4]+[("Fixed masks","fm","fm")])]
    return {"tab:second": tuning(r / "tuning"), "tab:test": first(r / "historical/first"), "tab:lab": labs(r / "historical/first"),
            "tab:second-store": second(*((r / "choice_corrected", f"N{n}") for n in (20, 40, 80))),
            "tab:planned": second((r / "historical/look", "N20"), (r / "historical/look", "N40")),
            "tab:look": second((r / "look_corrected", "N20"), (r / "look_corrected", "N10"), (r / "codecs/anscombe-zstd", "N1"), (r / "codecs/x265", "N20")),
            "tab:codecs": second((r / "codecs/x265-anscombe", "N20"), (r / "codecs/half-noise-steps", "N1")),
            "tab:layouts": supp.layouts(r), "tab:cells": supp.cells(r), "tab:iou": supp.overlap_tuning(r,TUNING),
            "tab:half": supp.half(r, number), "tab:null": supp.repeated(r, labels),
            "tab:real": supp.detector(r, labels, number), "tab:recordings": supp.recordings(r.parent / "benchmark")}


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    for label, lines in rows(sys.argv[1]).items():
        if len(sys.argv) == 3 and label != sys.argv[2]:
            continue
        print(f"% {label}")
        for l in lines:
            print(" & ".join(map(str, l)).rstrip() + r" \\")
