# Journal results

See [MAP.md](MAP.md) for each table, figure and command. The primary
experiment stores A1, a simulated reference, and compares the decode
with A1. The repeat comparisons are A2 against A1 and B2 against B1.

| Directory | Reading |
|---|---|
| `look_corrected/` | 40 test recordings, seeds 21 and 22. Table 5. The 20× run passes all ten conditions. The 10× run meets the nine analysis conditions and its own size target. |
| `choice_corrected/` | 19 validation recordings, seeds 11 and 12. Table 4. Suite2p recovery misses at 40×. At 80× both recoveries and Suite2p event F1 miss. |
| `tuning/second_corrected.tsv` | Eight tuning recordings. The five individual examples in Table 1 also appear at both overlaps in S5. |
| `codecs/` | Corrected comparisons with fitted Anscombe, half-noise steps and both x265 mappings. The two entropy coders for Anscombe return the same movie. |
| `overlap/` | S6, the four cell measures at IoU 0.5. At 20× both recovery limits miss on test. On validation, omitting the flagged recording d001861_ACC10_k1 changes CaImAn recovery to a miss at 0.5. At 0.8 the validation verdicts are unchanged. |
| `supplement/` | Repeat simulations, independent validation draws, two-detector logs, signal retention, development screens and processor timings. |
| `historical/` | First store, layouts, first-noise tuning, validation, comparators and 20×/40× test (S2). No corrected 40× test was run. |

## Columns and precision

- `m_N*.tsv` has one row per recording and endpoint. Columns `store`, `a`, `b` are the three comparisons above. `matched` and `new` divide matched and unmatched detections by the reference cell count. The latter can exceed one. Cell identity uses IoU 0.8 and trace and event pairing uses 0.5. `fm` uses the first four-frame correlation in the log.
- A reference without accepted cells gives undefined scores for that program. A repeat without usable pairs has undefined trace and event scores. A missing decoded score with reference cells counts as zero under `analysis/metrics_tsv.py`. The gate averages whichever repeats are defined and omits the difference when the store or both repeats are missing. It reverses the sign for new cells.
- `r_N*.tsv` reports raw bytes divided by encoded bytes on the halves. `exact` denotes the lossless fallback. The `inside` diagnostic compares with the worse repeat. The gate uses the mean. `s_N*.tsv` holds size measurements on the acquired movies. `sha256.tsv` identifies movies and stored files.
- Test codes 2, 3, 20.0 and 20.00 denote fitted Anscombe, half-noise steps, x265 on the transform and x265 on values. The unrenamed lab comparator tables are in `look_corrected/`. For a nonpositive fitted gain on SomArchon the Anscombe row uses the half-noise result. Both x265 variants miss five analysis limits.
- `verdict.txt` contains the rate-specific readings. Test `read.txt` includes the lab's subgroup diagnostics. For the two-photon grouping use the correction at the end of rule 7. The log directories include original reference classifications. The validation logs also cover tuning. The journal check restored integer matches from cell counts before dividing. Stored fractions are rounded, so a displayed last digit can vary. Keep row order for the 10,000 resamples with seed zero.
- In `historical/first/m.tsv`, a3 shares noise with the original. The 19 names in `clipped_halves.txt` had clipped repeats. These historical figures include them. `r_full.tsv` accounts for decoder inputs. The first store is archived here as measurements only.

`baselines.csv` contains the original lossless trials and wall times,
`lossless_test.csv` the frozen codec results, `shapes.tsv` the tuning
and test dimensions, and `noise_fit.tsv` the fits for all 67 recordings.

## Blosc correction

The review rerun in `blosc.tsv` and `blosc_medians.tsv` uses typed
16-bit arrays. It preserves the LZ4 settings, whole-frame chunks and
payload accounting. The original `baselines.csv` supplied bytes and is
retained for Figure 2. `make baselines` now writes a separate
`baselines-typed.csv` to avoid resuming a byte-input run. Use the
`zarr2_blosc_bytes` selector for the earlier code path. Timings from
different runs are descriptive only.
