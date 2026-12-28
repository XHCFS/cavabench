# Result tables

| Table | What it holds | Written by | Recordings |
|---|---|---|---|
| `baselines.csv` | size, seconds, peak memory and round trip of the eight lossless codecs | `benchmark/baselines.py`, 25 December 2026 | tuning and test, 48 |
| `lossless_test.csv` | size and round trip of the lossless codec | the frozen program, 28 December 2026 | test, 40 |
| `noise_fit.tsv` | gain, dark level and noise floors | `benchmark/noise.py`, 28 December 2026 | all 67 |
| `shapes.tsv` | frames, height and width | `figures/shapes.py`, 28 December 2026 | tuning and test, 48 |
| `look` | the one run of the second store at 20 and 40 times | `analysis/look.py`, 28 December 2026, 04:20 | test, 40 |
| `choice` | the second store at 20, 40 and 80 times | `analysis/metrics_tsv.py`, 28 December 2026 | validation, 19 |
| `first` | the first store, which keeps only the cells | `analysis/metrics_tsv.py` as it was on 26 December 2026 | test, 40 |
| `tuning/second.tsv` | how well two simulated recordings of the same activity agree | the runs of 27 December 2026 | tuning, 8 |

- `m_N20.tsv` has the nine measures at 20 times: `store` is the decoded movie against the original, `a` and `b` are two second recordings against theirs, and nan stands where nothing is defined.
- `r_N20.tsv` has the size. `exact` there means that a recording was stored without loss because it could not reach the size, `inside` that no measure is worse than the worse second recording by more than its limit.
- `sha256.tsv` has the hashes of the original, the stored file and the decoded movie of every recording. `analysis/compare.py` reads them.
- In `first/m.tsv` the column `a3` shares half of its noise with the original and `a2` none. `first/clipped_halves.txt` lists the recordings whose simulated noise was cut off at 0. The values of those 19 are no fair test.
- `first/r_full.tsv` counts every number that the decoder of the first store needs.
- The scripts of the first store itself and the layouts of the paper's Table S1 are not in this repository.
- A codec that you add gets a folder in `codecs`.
