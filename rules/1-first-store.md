# The first store on the test half

Rule written 26 December 2026, 12:38, before any test recording was read. The first store is called R2 and TX-R here, A1 is the recording plus drawn noise, A2 and A3 are the two simulated second recordings, and d is the store's value less theirs.

> - TX-R step 2 rule, written before any test run (one try).
>   - Files: the 40 test recordings of the test half, frozen (sha256sum -c), whole as stored.
>   - Per file, fixed before any test pixel is read: fs = the frame rate in the file's own published metadata (NWB rate or the Zenodo record). tau = the indicator's decay time constant from its original paper (GCaMP6f 0.7 s and GCaMP6s 1.25 s as Suite2p's documentation; jGCaMP7f, jGCaMP8f/m/s, XCaMP-Gf, jRGECO1a and the voltage indicators from their papers), each with its source, in a table the helper writes from metadata only. b = round(fs x tau / 2), at least 1. s = the smallest of 1, 2, 4 with b x s^2 >= 10, else 4. RBIN_STEP 3. A1, twins A2 / A3 (twin_noise seeds -11 / -12, W 0), sA1, L13, D13, S3, R2 built by the same commands as the dev files.
>   - Per file and tool (Suite2p here, CaImAn on Colab, fixed-mask): d = R2's metric minus the mean of A2's and A3's metric against A1, signed so higher is better (matched, minus new, corr, event F1, fixed-mask bin4 median).
>   - Gate 3b passes when (1) the median size ratio (raw bytes / R2's stored bytes as r2size.sh counts them) is at least 20x, with a 95% bootstrap interval over the files (10,000 resamples, seed 0), and (2) for every metric the median d has a 95% bootstrap lower bound at least -0.02 (matched, new, F1) or -0.005 (corr, fixed-mask).
>   - Undefined metrics, fixed now: a file where A2 or A3 matches no cell of A1 for a tool has no d for that tool's matched-cell metrics. It is listed, left out of those medians, and its count is reported. corr and F1 are only defined where matched cells exist.
>   - Reported alongside: the strict rule (Gate 3) per file, and the per-file single-draw count (R2 inside the worse twin's bar).
>   - A fail is a paper result. The next main campaign is chosen from which metric failed and on which labs.
> - Hypothesis: the median ratio passes (dev 24.3x; the test half has many small, slow 2P files at fs 1.9-15.7 Hz where b and s are large) with probability about 70%. CaImAn matched is the most likely failing clause, as on Allen where it sat at the bar. Voltage files (6 Cohen lab, 1 Han lab at 0.5-1 kHz) get b of a few frames and s 2 or 4. Suite2p may find few cells there, so the undefined rule matters most on them. Overall pass about 35%.
> - analysis/gate3b.py, written before any test run so the verdict is computed by code fixed in advance. Input: METRICS.tsv (file tool metric store a2 a3, nan where undefined) and RATIOS.tsv (file ratio). It computes d with new's sign flipped, the median d per tool and metric with a 95% bootstrap interval over the files (10,000 resamples, seed 0, a fresh generator per call), floors -0.02 (matched, new, f1) and -0.005 (corr, fm), and the median ratio with its interval against 20x. Fixed now: a tool and metric with no defined file fails, so a gate cannot pass because a tool is missing. The producer writes nan for the store and both twins of a file where A2 or A3 matches no A1 cell (the undefined rule above). [its test] (40 synthetic files): equal draws pass with the nan row counted as left out; the store 0.1 worse on new fails on s2p new; a median ratio of 19 fails. It prints OK.

## What came out (26 December 2026, 19:24)

**It fails, on the cells that CaImAn finds again.** The other nine conditions held. The table is `results/historical/first/m.tsv`, read by `analysis/gate3b.py`.

Three faults were found after the verdict, and none of them turns it.

- A3 shares half of the noise of A1, so it is not a second recording. Later runs use two complete pairs.
- On the nine recordings of dataset 000727 the regions of Suite2p are a median of two pixels wide, so they are not neurons. The conditions on traces and events rest mostly on them.
- On 19 of the 40 recordings the simulated second recordings had their noise cut off at 0 (`results/historical/first/clipped_halves.txt`). Their values are no fair test.

The size was first given as a median of 85.1 times. With every number its decoder needs it is 75.4 times (`results/historical/first/r_full.tsv`).
