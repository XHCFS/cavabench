# Reading X: the frozen store on the published recordings themselves
Written 29 December 2026, 18:55 CET, before any kernel of this reading was written or run.

Why: every lossy result of the paper compresses A1 = X + e, which has twice the noise variance of the published recording X.
A reader asks whether the store behaves the same on X itself.

What runs, on each of the 40 test recordings of the corrected look (lists /home/lab/tmp/e103/look/t0.txt to t4.txt, same frame step, rate and decay time):
- the frozen program and scripts of /home/lab/tmp/e111/pl (hashes pl.sha256), unchanged, except pipe.sh, which takes X in place of A1 and draws no noise
- the store at 20 times smaller than raw, built from X (one.py rung 20)
- Suite2p and CaImAn with the frozen settings on X and on the decoded store, and the fixed-mask traces of the Suite2p cells of X
- one run, read once by a reader written before any result

What is reported, descriptive only, with no pass or fail, because no second recording at the noise of X exists:
1. median size of the files, times smaller than raw
2. share of the accepted cells of X found again in the store at mask overlap 0.8 and 0.5, Suite2p and CaImAn, median and 95% bootstrap interval over recordings where X has a cell, and new cells over the cells of X
3. median correlation of matched traces, and of the fixed-mask traces, averaged over 4 frames
4. pixel noise of the store over that of X, and the variance of cell traces over that of X
5. the same numbers for the A1 run (already archived, results/look_corrected), beside them

Crashes as in the paper: a store crash gives 0, a crash on X leaves the recording out and names it.
Whatever comes out goes into the paper as one paragraph and one supplementary table.
Forecast before the run: shares found again on X at least as high as on A1, 70%.
