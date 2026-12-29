# Journal tables and figures

Run commands from the repository root with the packages in
`environment/figures.txt`. Input paths below are relative to `results/`
unless marked otherwise. For each table run
`python3 figures/tables.py results tab:LABEL` with the exact last argument
in the command column. This prints the body as LaTeX rows. `make tables`
prints all bodies to `results/tables.tex` and compares them with the
archived sources in `paper/` through S9.

| Table | Files | Command argument |
|---|---|---|
| 1 · simulated repeats | `tuning/second_corrected.tsv`, paired counts and four-frame correlations | `tab:second` |
| 2 · first store | `historical/first/m.tsv`, `r_full.tsv` | `tab:test` |
| 3 · first store by lab | Same two files and `historical/first/clipped_halves.txt` | `tab:lab` |
| 4 · validation | `choice_corrected/{m,r}_N{20,40,80}.tsv`, `verdict.txt` | `tab:second-store` |
| 5 · corrected test | `look_corrected/{m,r}_N{20,10}.tsv`, `verdict.txt`, `codecs/anscombe-zstd/{m,r}_N1.tsv`, `codecs/x265/{m,r}_N20.tsv` | `tab:look` |
| S1 · layouts | `historical/layouts/` logs and journal extracts. The formatter reads the lab's audited values on lines 68–75 of the supplement from `provenance/check_journal_supplementary.tsv` | `tab:layouts` |
| S2 · first noise | `historical/look/{m,r}_N{20,40}.tsv` and `verdict.txt` | `tab:planned` |
| S3 · further codecs | `codecs/x265-anscombe/{m,r}_N20.tsv`, `codecs/half-noise-steps/{m,r}_N1.tsv` | `tab:codecs` |
| S4 · reference cells | `{look_corrected,choice_corrected}/r_N20.tsv` for names and `logs/NAME/{s,c}A1/iscell.npy` and `logs/NAME.log` for counts | `tab:cells` |
| S5 · tuning overlap | `choice_corrected/logs/NAME.log`, A2 and B2 lines and `logs/NAME/{s,c}{A,B}1/iscell.npy` | `tab:iou` |
| S6 · test and validation overlap | `overlap/test_*.tsv`, `overlap/validation_*.tsv`, `overlap/verdict.txt`, `supplement/fair05.txt` | `tab:half` |
| S7 · repeat substitutions | `supplement/null.txt`, “one pair undefined, counts as 0” rows. Caption uses `supplement/draws/` and `supplement/c119.log` | `tab:null` |
| S8 · two detectors | `supplement/detectors/z*.log`, `supplement/detectors/read.txt`, first two comparisons in `supplement/c119.log` | `tab:real` |
| S9 · construction of all 67 recordings | `../benchmark/recordings.tsv` supplies half, name, dataset, series (or TIFF path), plane, frame step and frames kept | `tab:recordings` |
| S10 · PMD | `codecs/pmd/{m,r}_N{30,31,32}.tsv`, `codecs/pmd/read.txt`, `codecs/pmd/names.txt`, `codecs/pmd/logs/`. Scripts in `../analysis/supplement/pmd/`, and the analysis scripts already in `analysis/` whose hashes are in `pmd40.sha256` | `read.txt` |

The six PDFs live in `paper/figs/`. The plot scripts share
`figures/common.py` and `figures/labs.tsv`. Each target runs the
corresponding numeric test before drawing the plot.

| Figure | PDF | Inputs | Command |
|---|---|---|---|
| 1 | `benchmark.pdf` | `shapes.tsv`, checked against `baselines.csv` | `make figure-benchmark` |
| 2 | `ratios.pdf` | `blosc.tsv` (typed Blosc) and `baselines.csv` (other exact codecs) on acquired movies, Table 2 and corrected 20× Table 5 sizes and scores on simulated references | `make figure-ratios` |
| 3 | `disagree.pdf` | `historical/first/m.tsv`, `historical/first/clipped_halves.txt` | `make figure-disagree` |
| 4 | `fair_first.pdf` | `historical/first/m.tsv` | `make figure-fair_first` |
| 5 | `size.pdf` | Table 4 metrics and ratios, corrected noise | `make figure-size` |
| 6 | `fair_second.pdf` | `look_corrected/m_N20.tsv` | `make figure-fair_second` |

## Checking the underlying experiments

```sh
make check
for n in 20 10; do
    python3 analysis/gate3b.py results/look_corrected/m_N$n.tsv results/look_corrected/r_N$n.tsv "$n"
done
for n in 10 20 40 80; do
    python3 analysis/gate3b.py results/choice_corrected/m_N$n.tsv results/choice_corrected/r_N$n.tsv "$n"
done
python3 analysis/gate3b.py results/historical/look/m_N40.tsv results/historical/look/r_N40.tsv 40
python3 analysis/overlap.py results/look_corrected/logs results/look_corrected/m_N20.tsv N20
python3 analysis/supplement/fair05.py
OPENBLAS_NUM_THREADS=1 python3 analysis/supplement/null.py
OPENBLAS_NUM_THREADS=1 python3 analysis/supplement/c119.py
```

The last three commands are optional checks from the stored measurements.
They read the S6 comparisons, run the S7 simulation, and read S8, the JPEG XL
speed experiment and the new validation draws respectively. For S8 the
calibration criterion uses the median and the store uses the lower bound.
The simulation files use Python 3.13 as in the lab.

Table S10 is the reading in `codecs/pmd/read.txt`. The archived sources in
`paper/` stop at S9, so `make tables` does not print S10. The lossy speed
of the Allen tuning recording is `supplement/speed/lossy/allen.txt`, the
three runs behind the medians 13.6 and 56.3 million pixels a second and
the peak of 116 MB. `supplement/speed/lossy/allen.sh` repeats the command
of that run.

With the two imaging environments and codec built as in the README,
`make look` runs the corrected 20× and 10× test. Use
`make look RUNGS="20 10 2 3 20.0 20.00"` to include comparators
(FFmpeg with libx265 required), `make analyses HALF=validation` for
Table 4 and `make look NOISE=first` for S2. Use separate run folders
when changing settings. The historical first store and S1 screens
have table readers only.

## Provenance

The two `provenance/check_journal_*.tsv` audits use the lab's original
filenames and line numbers in the pre-review TeX. They identify each
reported value and its source. `helper/paper_src/e110/n/root` maps to
`look_corrected` and `e112/v/root` to `choice_corrected`. The store
tables have an added N before the rate. Logs are grouped under `logs/`.
In the test run suffixes 2, 3, 20.0 and 20.00 identify the comparators
in the order given in [README.md](README.md). Their original tables are
retained alongside the versions named by codec for the leaderboard.

The lab's local benchmark revision 8c75394 supplied the run wrappers,
leaderboard and formatted exports. The test scripts and validation scripts
are identified separately in `rules/`. Reference classifications, detector
logs and new draws come from the run directories used by the lab readers
(e110/n, e112/v, e114/r and e117/draws). The audit paths describe the
lab archive and are not dependencies of the table commands. The
`SHA256SUMS` here records the deposited files at packaging time.

`make figure-ratios` plots the 40 exact 16-bit Blosc reruns from
`blosc.tsv` (median 1.40×, see `blosc_medians.tsv`). The archived
Figure 2 and its journal caption use byte input (1.01×). Reproduce
that version with `make figure-ratios BLOSC=-` or `make paper`.
With the 40 files in `data/test`, the equivalent benchmark command is
`python3 benchmark/baselines.py runs/blosc-typed.csv zarr2_blosc $(find data/test -name '*.npy' | sort)`
after creating `runs/`. The paired report was made by
`python3 ../analyses/blosc.py data/test` in the revision workspace.

## The store on the published recordings (arXiv v2, Results)

The rule, written before the run, is `results/published/x-rule.md` (hash in `x-rule.sha256`).
The pipeline is the frozen one with only `pipe.sh` changed (`analysis/supplement/published/pipe.sh`, changes in `CHANGES.md`, hashes in `plx.sha256`).
`results/published/logs/` holds the log of each of the 40 recordings.
`read.txt` is the one reading by `read_x.py`.
`recount.txt` gives the same medians from the `s2p N20` and `cm N20` lines of the logs, because `read_x.py` runs the Suite2p matcher on the CaImAn folders.
Its rows marked "same names as X" repeat the full rows and are not a paired comparison.

## The prospective reading on 39 fresh recordings (arXiv v2, Results)

`results/fresh/rule.md` is the rule and the fixed list, as written before any kernel started.
`fresh.tsv`, `left_out.tsv` and the kernel lists `f0.txt` to `f4.txt` match the hashes in `lists.sha256`.
`read.txt` is the one reading of the verdict by `analysis/supplement/fresh/read_fresh.py`, and `read05.txt` the reading at a mask overlap of 0.5 by `fair05.py`.
`results/fresh/logs/` holds the log of each of the 39 recordings.
