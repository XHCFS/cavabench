<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.png">
  <img src="assets/banner-light.png" alt="CaVaBench. Does compressed brain imaging still give the same science?">
</picture>

# CaVaBench

CaVaBench measures how small calcium and voltage imaging recordings can be stored, and whether Suite2p and CaImAn still find the same cells, traces and events in them. It has 48 public recordings from 12 labs with frozen checksums, a fair rule as code, the rules of every run as they were written before it, and every table and figure of the paper.

[Leaderboard](#leaderboard) · [Add your codec](#add-your-codec) · [Reproduce the paper](#reproduce-the-paper) · [The fair rule](#the-fair-rule) · [Limits](#limits) · [Cite](#cite)

```sh
git clone https://github.com/XHCFS/cavabench && cd cavabench
pip install -r environment/figures.txt
make figures        # tests and draws the paper's figures and tables, about a minute, no download
```

## Leaderboard

The 40 test recordings, 33 from photomultipliers and 7 from cameras. A size is the median over the recordings with its 95% bootstrap interval.

<!-- leaderboard -->
| Codec | Times smaller than raw | 95% interval | Checked | Verdict |
|---|---:|---|---|---|
| secondtake at 20 times | 20.01 | 20.01 to 20.01 | 10 of 10 conditions | passes |
| secondtake, lossless | 1.87 | 1.69 to 2.06 | 40 of 40 bit for bit | exact |
| JPEG XL, effort 7 | 1.83 | 1.68 to 2.01 | 40 of 40 bit for bit | exact |
| FFV1 | 1.59 | 1.53 to 1.78 | 40 of 40 bit for bit | exact |
| zstd -22, long window | 1.59 | 1.45 to 1.73 | 40 of 40 bit for bit | exact |
| zstd -19 | 1.57 | 1.45 to 1.72 | 40 of 40 bit for bit | exact |
| Zarr 3 default (zstd) | 1.54 | 1.43 to 1.67 | 40 of 40 bit for bit | exact |
| gzip -9 | 1.48 | 1.38 to 1.62 | 40 of 40 bit for bit | exact |
| Zarr 2 default (Blosc, LZ4) | 1.01 | 1.00 to 1.01 | 40 of 40 bit for bit | exact |
| first store, cells only (not a file format) | 75.40 | 51.33 to 107.61 | 9 of 10 conditions | fails |
| secondtake at 40 times | 40.03 | 40.02 to 40.04 | 7 of 10 conditions | fails |
| x265, lossless | 1.66 | 1.51 to 2.17 | 30 of 40 bit for bit | not exact |
<!-- end of leaderboard -->

- *Exact* means that every recording came back bit for bit. *Passes* means that all ten conditions of the fair rule hold.
- **The pass of `secondtake` at 20 times held with corrected noise.** The drawn noise of the first reading had a fault ([Limits](#limits)); the reading with corrected noise also met all ten conditions, checked by a separate program.
- `secondtake` is the codec of the paper, at https://github.com/XHCFS/secondtake.
- The Anscombe codecs and x265 with loss are not listed yet. Their reading under the fair rule is not finished.
- The first store counts the numbers its decoder needs. It was never a finished file format.

## Add your codec

Give two shell commands, one that writes your file and one that reads it back to a `.npy` movie.

```sh
make fetch HALF=test DATA=data
benchmark/add_codec.sh my-codec data lossless "my-codec -c {in} {out}" "my-codec -d {in} {out}"
benchmark/add_codec.sh my-codec data 20 "my-codec -c -r {size} {in} {out}" "my-codec -d {in} {out}"
```

The first form checks that every recording comes back exactly. The second runs the fair rule at 20 times smaller than raw, on the same noisy movies as the published run. It needs the two environments of `make env` in `PY` and `CM_PY`, and `make tool`. A recording that misses the size counts as stored exactly by `secondtake`, as in the paper. Use 1 as the size for a codec that has no such setting. The commands run in another folder, so give full paths. Both write a folder in `results/codecs` and a row in the table above. Tune on `HALF=validation`, and run the test half once. [CONTRIBUTING.md](CONTRIBUTING.md) says how to send in a result.

## Reproduce the paper

| Command | What it does | Time | Disk |
|---|---|---|---|
| `make figures` | tests and draws all figures but the one that needs movies, and 5 of the paper's 6 tables, from the shipped results | 1 minute | 1 MB |
| `make analyses` | fetches the 19 validation recordings, stores them, runs Suite2p and CaImAn, prints each value beside the published one | 10 to 15 machine hours for all 19, estimated. The lab's own run took 6 and reused half of the analyses | 4 GB of data, up to 10 GB while it runs |
| `make look` | the one run on the 40 test recordings, from the download to the verdict | 7 machine hours on 4 cores and 30 GB with two recordings side by side, longer one by one | 6 GB of data, up to 10 GB while it runs |
| `make paper` | the figures and then the PDF, needs [tectonic](https://tectonic-typesetting.github.io) | 2 minutes | 100 MB |

Take a few recordings first, with `make analyses ONLY=ACC`. Each recording is checked against its frozen checksum, and each stored movie against the hash of the published run.

`make env` makes two environments with the pinned versions, one with Suite2p and one with CaImAn, from a `python3` that is 3.13 as in the lab, and prints the two settings that `make analyses` and `make look` take. Without `CM_PY` the analyses leave CaImAn out. The largest test recording needs 10 GB of memory in Suite2p, and CaImAn more. `make tool` builds the program under test from the tool's repository and compares its sources with the frozen hashes.

The lab ran the 40 recordings on Kaggle, on five machines with two recordings side by side. `make look` does the same steps on one machine, one recording after the other. Other targets are `make baselines`, `make noise` and `make figure-example`, the figure that needs movies.

## The fair rule

Two recordings of the same activity differ by their noise, and the programs do not repeat their own result on them. So a decoded movie is asked to be no further from the original than a second recording would be.

1. Gaussian noise with the statistics of the recording is added to it and subtracted from it. That gives an original and a second recording whose noise is independent when the noise is Gaussian.
2. The codec stores the original. Suite2p and CaImAn run on the original, the decoded movie and the second recording with the same settings.
3. Nine measures compare each with the original: cells found again, new cells, trace correlation and event F1 for both programs, and the correlation of traces read with the same masks.
4. For each measure, the median over recordings of the codec's value less the second recordings' has a 95% interval. Its lower end has to be at least -0.02, or -0.005 for correlations.
5. The tenth condition is a median of at least 20 times smaller than raw.

The code is `analysis/gate3b.py`, and `analysis/pipe.sh` does all steps on one recording. The strict rule, near equality with the original itself, is `analysis/side87.py`.

## Limits

- **The rule holds for the typical recording, not for each one.** A lab with one recording cannot read a guarantee from it.
- **Most recordings hold few cells.** Suite2p accepted ten or more in 14 of the 40 test recordings, and CaImAn in 3.
- **The 40 have been read twice with our stores**, once with the first and once with the second. A new design should be judged on new recordings too.
- **The drawn noise is too strong on 17 of the 40 test recordings** when it is summed over the area of a cell, so the rule is too lenient there. A reading with corrected noise is under way.
- Two-photon alone and camera voltage alone do not pass at 20 times. Both fail the lower end of CaImAn's cells found again.
- Five of the 21 data sets are drafts in the DANDI archive and can change. A failed checksum shows it.

## What is where

| Folder | Content |
|---|---|
| `benchmark` | the 67 recordings with source, settings and checksums, the download, the baselines, the leaderboard |
| `analysis` | the frozen scripts of the fair and the strict rule, and the runs |
| `rules` | each rule as it was written before its run, with what came out, and the hashes of the one run |
| `results` | the result tables, with a list of what wrote them |
| `figures`, `paper` | the code of every figure and table, and the paper |
| `environment` | pinned versions |

The recordings belong to the labs that made them. `benchmark/README.md` names each data set with its licence and paper.

## Cite

Cite the paper and this repository, [CITATION.cff](CITATION.cff) has both, and the data sets that you use, from `benchmark/datasets.bib`. The code is under the Apache-2.0 licence.
