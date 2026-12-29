<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.png">
  <img src="assets/banner-light.png" alt="CaVaBench. Does compressed brain imaging still give the same science?">
</picture>

# CaVaBench

CaVaBench tests compression of calcium and voltage imaging movies with Suite2p, CaImAn and fixed masks. The 48 recordings from 12 labs comprise 8 tuning and 40 test recordings. A separate set of 19 recordings helped select the store.

**Journal result.** At 20×, secondtake met all nine analysis limits and the size requirement on the 40 test recordings with corrected noise and mask IoU 0.8. The codec stored a simulated reference with roughly twice the acquired noise variance. Each endpoint uses its own eligible recordings. At IoU 0.5 both recovery measures missed. The 40× failure belongs to the earlier noise model.

[Table and figure map](results/MAP.md) · [Test verdicts](results/look_corrected/verdict.txt) · [Validation](results/choice_corrected/verdict.txt) · [Rules](rules/README.md)

[Leaderboard](#leaderboard) · [Add your codec](#add-your-codec) · [Reproduce the paper](#reproduce-the-paper) · [The fair rule](#the-fair-rule) · [Limits](#limits) · [Cite](#cite)

```sh
pip install -r environment/figures.txt
make figures        # tests and draws the paper's figures and tables, about a minute, no download
```

## Leaderboard

The 40 test recordings, 33 from photomultipliers and 7 from cameras. A size is how many times smaller than raw, the median over the recordings with its 95% bootstrap interval.

<!-- leaderboard -->
| Codec | Size on the recordings | Size on the halves | Measures held | Verdict |
|---|---|---|---|---|
| secondtake at 20 times | 20.01 (20.01 to 20.01) | 20.01 (20.01 to 20.01) | 9 of 9 | passes |
| secondtake at 10 times | 10.00 (10.00 to 10.00) | 10.00 (10.00 to 10.00) | 9 of 9 | meets the nine |
| Anscombe codec, Blosc (dj-photon-codecs) | 6.18 (4.78 to 7.26), 36 of 40 | 4.50 (3.97 to 5.56) | 9 of 9 | meets the nine |
| Anscombe codec, zstd (atlab) | 4.65 (4.34 to 5.43), 36 of 40 | 4.46 (4.02 to 5.02) | 9 of 9 | meets the nine |
| steps of half the noise, zstd | not measured | 3.77 (3.71 to 3.78) | 9 of 9 | meets the nine |
| secondtake, lossless | 1.87 (1.69 to 2.06) |  |  | exact |
| JPEG XL, effort 7 | 1.83 (1.68 to 2.01) |  |  | exact |
| FFV1 | 1.59 (1.53 to 1.78) |  |  | exact |
| zstd -22, long window | 1.59 (1.45 to 1.73) |  |  | exact |
| zstd -19 | 1.57 (1.45 to 1.72) |  |  | exact |
| Zarr 3 default (zstd) | 1.54 (1.43 to 1.67) |  |  | exact |
| gzip -9 | 1.48 (1.38 to 1.62) |  |  | exact |
| Blosc, LZ4 (16-bit shuffle) | 1.40 (1.32 to 1.49) |  |  | exact |
| Blosc, LZ4 (historical byte input) | 1.01 (1.00 to 1.01) |  |  | exact |
| first store, cells only (not a file format), first noise | not measured | 75.40 (51.33 to 107.61) | 8 of 9 | fails |
| secondtake at 40 times, first noise | not measured | 40.03 (40.02 to 40.04) | 6 of 9 | fails |
| x265 at 20 times | not measured | 20.09 (20.07 to 20.12) | 4 of 9 | fails |
| x265 on the Anscombe transform at 20 times | not measured | 20.08 (20.05 to 20.12) | 4 of 9 | fails |
| x265, lossless | 1.66 (1.51 to 2.17), 30 of 40 |  |  | not exact |
<!-- end of leaderboard -->

- Blosc with typed 16-bit input returned all 40 movies exactly. The archived Figure 2 used byte input, which gave a smaller compression ratio. See [the paired measurements](results/blosc.tsv). The ten lossless x265 pipeline failures all occurred in 001565. The stage responsible is unresolved.
- **There are two sizes because the fair rule cannot read a recording itself.** It adds noise to it and subtracts the same noise, and stores one of the two halves ([The fair rule](#the-fair-rule)). A half has twice the noise variance of the recording, so an exact codec or one with fixed steps makes larger files of it. The measures belong to the halves.
- *Exact* means that every recording came back bit for bit. *Passes* means that all ten conditions of the fair rule hold, which are the nine measures and a median of at least 20 times. *Meets the nine* means that the nine measures hold at a smaller ratio. Both are with cells matched at a mask overlap of 0.8, and [not at 0.5](#with-cells-matched-at-an-overlap-of-05).
- The Anscombe codec has the gain and dark level that we fitted on the halves. On the acquired recordings it uses the package estimates, available for 36 of the 40. On the simulated SomArchon reference the fitted gain was nonpositive, so the half-noise codec supplied that observation.
- Rows marked *first noise* were read with a noise that is too strong in places ([Limits](#limits)). Those rows were not repeated with the correction. With that noise the Anscombe codec met eight of the nine measures and x265 three.
- `secondtake` is the codec of the paper, at https://github.com/XHCFS/secondtake.
- The first store counts the numbers its decoder needs. It was never a finished file format.

### With cells matched at an overlap of 0.5

The rule counts a cell as found again when the two masks overlap by at least 0.8 (intersection over union), a limit fixed before the run. At 0.5 a second recording finds more cells again, so a codec has to reach more. **At 0.5 secondtake misses two of the ten conditions at 20 times and one at 10 times.** This reading was not planned.

Each entry is the median difference to a second recording with its 95% interval, higher is better, and the limit is -0.02. The other five measures do not depend on the overlap. The first six rows are the 40 test recordings.

| Codec | Suite2p, cells found again | Suite2p, new cells | CaImAn, cells found again | CaImAn, new cells |
|---|---|---|---|---|
| secondtake at 20 times | **fails**, 0.000 (-0.024 to 0.021) | 0.253 (0.101 to 0.444) | **fails**, 0.000 (-0.083 to 0.112) | 0.167 (0.020 to 0.250) |
| secondtake at 10 times | 0.096 (0.000 to 0.201) | 0.245 (0.210 to 0.443) | **fails**, 0.000 (-0.083 to 0.052) | 0.125 (0.000 to 0.250) |
| Anscombe codec | 0.096 (0.000 to 0.408) | 0.287 (0.089 to 0.540) | **fails**, 0.000 (-0.100 to 0.000) | **fails**, 0.000 (-0.083 to 0.136) |
| steps of half the noise | 0.294 (0.244 to 0.495) | 0.394 (0.299 to 0.581) | 0.000 (0.000 to 0.138) | 0.125 (0.000 to 0.250) |
| x265 at 20 times | **fails**, 0.000 (-0.577 to 0.106) | **fails**, -0.601 (-2.500 to 0.333) | **fails**, -0.083 (-0.167 to 0.000) | **fails**, -0.250 (-0.715 to -0.094) |
| x265 on the Anscombe transform at 20 times | **fails**, -0.028 (-0.577 to 0.033) | **fails**, -0.101 (-1.583 to 0.343) | **fails**, 0.000 (-0.083 to 0.151) | **fails**, 0.000 (-0.125 to 0.059) |
| secondtake at 20 times, 19 validation recordings | 0.052 (0.010 to 0.085) | 0.176 (0.083 to 0.397) | 0.024 (-0.006 to 0.118) | 0.082 (0.038 to 0.124) |
| secondtake at 20 times, the same without `d001861_ACC10_k1` | 0.047 (0.010 to 0.100) | 0.214 (0.089 to 0.397) | **fails**, 0.019 (-0.033 to 0.118) | 0.083 (0.038 to 0.116) |
| secondtake at 40 times, 19 validation recordings | **fails**, -0.077 (-0.160 to 0.000) | 0.197 (0.030 to 0.404) | **fails**, -0.039 (-0.064 to -0.002) | 0.088 (0.000 to 0.176) |
| secondtake at 80 times, 19 validation recordings | **fails**, -0.151 (-0.229 to -0.046) | 0.255 (0.000 to 0.476) | **fails**, -0.110 (-0.168 to -0.033) | 0.164 (0.014 to 0.236) |

On the 19 validation recordings all four hold at 20 times, but not without `d001861_ACC10_k1`. Its simulated noise had failed a check before the reading, and it was decided then that the stricter of the two readings counts. So the validation recordings miss a condition at 0.5 as well. They were also used to choose the store.

## Add your codec

Give two shell commands, one that writes your file and one that reads it back to a `.npy` movie.

```sh
pip install h5py==3.16.0 remfile==0.1.17 requests==2.34.2 tifffile==2026.12.12  # for make fetch, beside environment/figures.txt
make fetch HALF=test DATA=data
benchmark/add_codec.sh my-codec data lossless "my-codec -c {in} {out}" "my-codec -d {in} {out}"
benchmark/add_codec.sh my-codec data 20 "my-codec -c -r {size} {in} {out}" "my-codec -d {in} {out}"
```

The first form checks that every recording comes back exactly. The second runs the fair rule at 20 times smaller than raw, on the same noisy movies as the published run with the corrected noise. It needs the two environments of `make env` in `PY` and `CM_PY`, and `make tool`. A recording that misses the size counts as stored exactly by `secondtake`, as in the paper. Use 1 as the size for a codec that has no such setting. The commands run in another folder, so give full paths. Both write a folder in `results/codecs` and a row in the table above. Tune on `HALF=dev` and `HALF=validation`, and run the test half once. [CONTRIBUTING.md](CONTRIBUTING.md) says how to send in a result.

## Reproduce the paper

| Command | What it does | Time | Disk |
|---|---|---|---|
| `make figures` | draws six journal figures and checks the archived table rows | 1 minute | 1 MB |
| `make analyses` | fetches the 19 validation recordings, stores them, runs Suite2p and CaImAn, prints each value beside the published one | 10 to 15 machine hours for all 19, estimated. The lab's own run took 6 and reused half of the analyses | 4 GB of data, up to 10 GB while it runs |
| `make look` | the second store at 20 and 10 times on the 40 test recordings, from the download to the verdict | 7 machine hours on 4 cores and 30 GB with two recordings side by side, longer one by one | 6 GB of data, up to 10 GB while it runs |
| `make paper` | the figures and both journal PDFs, needs [tectonic](https://tectonic-typesetting.github.io) | 2 minutes | 100 MB |

`make analyses` and `make look` draw the corrected noise. `NOISE=first` takes that of the first look, which ran at 20 and 40 times. `RUNGS="20 10 2 3 20.0 20.00"` before `analysis/look.sh` adds the codecs of today, `analysis/one_test.py` says which number is which.

Take a few recordings first, with `make analyses ONLY=ACC`. Each recording is checked against its frozen checksum, and each stored movie against the hash of the published run.

`make check` tests the hashes, the leaderboard, the figures and the tables without a recording or the network, in about two minutes. It and `make figures` warn that `d000168_8s_472181_c01` is left out. This is expected, because Suite2p accepted no cell in the half that is stored, and no codec has a value there for Suite2p or for the same masks.

`make env` makes two environments with the pinned versions, one with Suite2p and one with CaImAn, from a `python3` that is 3.13 as in the lab, and prints the two settings that `make analyses` and `make look` take. Without `CM_PY` the analyses leave CaImAn out. The largest test recording needs 10 GB of memory in Suite2p, and CaImAn more. `make tool` builds the program under test from the tool's repository and compares its sources with the frozen hashes.

The lab ran the 40 recordings on Kaggle, on five machines with two recordings side by side. `make look` does the same steps on one machine, one recording after the other. Other targets are `make baselines`, `make noise` and `make figure-example`, a historical example that needs movies.

## The fair rule

Two recordings of the same activity differ by their noise, and the programs do not repeat their own result on them. So a decoded movie is asked to be no further from the original than a second recording would be.

1. For each of two seeds add and subtract a Gaussian draw from the acquired movie X. The first pair is A1 and A2, the second B1 and B2. The corrected model uses third temporal differences and local 16 × 16 blocks. Independent halves would require matching noise covariances and independent, jointly Gaussian noise conditional on the signal. Estimates from X do not establish this.
2. Store A1. Compare the decode with A1 and each repeat with its own reference. The four measures per program are cells found again, new cells per reference cell, trace correlation and event F1. The ninth is the correlation with fixed masks.
3. Subtract the mean of the available repeats from the store value, reversing the sign for new cells. Exclude an undefined difference per endpoint. See [the data dictionary](results/README.md) for missing values.
4. For each median difference require a 95% recording bootstrap lower endpoint of at least −0.02, or −0.005 for correlations. Also require a median size ratio of at least 20 for the original rule. The 10× test has its own size target.

The implementation is in `analysis/gate3b.py`, `analysis/metrics_tsv.py` and `analysis/pipe.sh`. The stricter comparison with the reference alone is in `analysis/side87.py`.

## Limits

- **The nine marginal medians give no joint guarantee for an individual recording or a new laboratory.** Seven labs contribute the test recordings.
- **The pass at 20 times depends on the overlap at which two cells count as the same.** It holds at 0.8 and [not at 0.5](#with-cells-matched-at-an-overlap-of-05), where the cells found again in Suite2p and in CaImAn miss the limit.
- **Most recordings hold few cells.** Suite2p accepted ten or more in 14 of the 40 test recordings, and CaImAn in 3.
- **The second store was read twice on the 40, and passed at 20 times both times.** The first noise was too strong on 17 of them when it is summed over the area of a cell, which prompted the correction. Flicker, movement and fast signals can remain in both halves. Their effect on the verdict can vary by endpoint. `rules/7-corrected-look.md` has the rule, written before the second look.
- **The first store was read on the same 40 before.** A new design should be judged on new recordings too.
- The 31 two-photon recordings alone, without the two whose laser was blocked, meet all ten conditions at the overlap of 0.8. At 0.5 they miss the same two as all 40. The seven camera recordings alone miss two of them, CaImAn's cells found again and its new cells.
- In seven two-detector recordings, 93–95% of the second detector comparison noise was simulated. The store passed against those partly real repeats, but simulated repeats were too lenient for CaImAn new cells.
- Five of the 21 data sets are drafts in the DANDI archive and can change. A failed checksum shows it.

## What is where

| Folder | Content |
|---|---|
| `benchmark` | the 67 recordings with source, settings and checksums, the download, the baselines, the leaderboard |
| `analysis` | the frozen scripts of the fair and the strict rule, and the runs |
| `rules` | each rule as it was written before its run, with what came out, and the hashes of both looks |
| `results` | the result tables, with a list of what wrote them |
| `figures`, `paper` | the journal snapshot, figure code and table readers |
| `environment` | pinned versions |

The recordings belong to the labs that made them. `benchmark/README.md` names each data set with its licence and paper.

## Cite

Cite the paper and this repository, [CITATION.cff](CITATION.cff) has both, and the data sets that you use, from `benchmark/datasets.bib`. The code is under the Apache-2.0 licence.
