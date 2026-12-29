# Which sizes the one run may read

Rule written 27 December 2026, 11:15, before the run. T3 is the second store and step 2d the choice described in `2-choice-of-the-store.md`.

> - Why: the look at the test half is taken once. If it reads 20x only, a store that would pass at 40x is never shown to do so. Larger sizes can be read in the same look without weakening it when their order is fixed beforehand: 40x is read only if 20x passes, 80x only if 40x passes (a fixed sequence of tests, each at the full level). The paper also lacks a curve of size against analysis.
> - **Rule**: a size enters the look's sequence only if its smallest share on these 19 recordings (the measure of step 2d) is 0.65 or more. The gate itself stays 20x, whatever the larger sizes do.
> - Hypothesis: 40x enters (60%), 80x does not (75%).

## What came out (27 December 2026, 16:21)

> - All five kernels without a failure or a crash line, pl8.sha256 unchanged. share.py on T3 of the prototype, share of files at or above the floor:
>   | | s2p matched | s2p new | s2p corr | s2p F1 | cm matched | cm new | cm corr | cm F1 | fixed masks | smallest |
>   |---|---|---|---|---|---|---|---|---|---|---|
>   | 20x (step 2d) | 1.000 | 1.000 | 1.000 | 1.000 | 0.882 | 0.824 | 1.000 | 1.000 | 1.000 | 0.824 |
>   | **40x** | 0.750 | 0.938 | 0.929 | 0.857 | **0.706** | 0.882 | 1.000 | 1.000 | 1.000 | **0.706, enters** |
>   | 80x | 0.438 | 0.875 | 0.857 | 0.714 | **0.412** | 0.824 | 1.000 | 0.933 | 1.000 | **0.412, stays out** |
> - The rule asks for 0.65. Hypothesis (40x enters, 80x does not): right on both. **The look reads 20x, then 40x if 20x passes, and nothing beyond.**

These are the files of the prototype. The final program was read again on 28 December at 02:13. It met all ten conditions at 20 times and failed one at 40 times, CaImAn's cells found again. Its files are in `results/historical/choice`.
