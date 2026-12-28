# The one run of the second store on the test half

Rule written 27 December 2026, 11:19. No test recording had been read for it. T3 is the second store and `gate3b.py` the fair rule. Cycles are working sessions of the lab.

> Collected from cycles 96, 99 and 100, with the open points closed. What is new here is marked.
> 1. **The store** is T3 as the C library writes it. The size is the file on disk, and the programs read the movie that a separate process decodes from that file.
> 2. **Step 2e, new: the C version has to be the design.** It runs on the 19 recordings of step 2d with the kept analyses of A1 to B2. It is fit when every file is 20 times smaller on disk or says that it cannot be, its smallest share is 0.65 or more, no measure's median d lies under that of the prototype by more than its floor, and Kaggle and this server decode the same hash. Only differences from [a file of the lab] may be repaired, nothing is tuned.
> 3. **Freeze**: the hashes of every script, of the C sources, of the binary and of the file lists go into this file before the first test kernel is pushed.
> 4. **Run**: the 40 test files, noise seeds 21 and 22, the default settings of c87, both programs and the fixed masks, Suite2p with today's guard. One file is read whole in one kernel.
> 5. **Verdict**: gate3b.py at 20x on all 40 files and again on the lossy ones alone. Both must pass. That is Gate 3b, and nothing below changes it.
> 6. **Larger sizes, new**: 40x and then 80x in the same run, if the 19 recordings let them in (rule above). Each is read like point 5, and only if the size before it passed. The first that fails ends the sequence.
> 7. A recording that cannot reach a size is stored bit-exact for that size and counts with its exact ratio.
> 8. **Crashes, new**: when a program crashes on a reference or a second recording, the file runs once more with the same scripts. If it crashes again, that program's measures are undefined for that file, as when no cell is found, and the file is named. When it crashes on the store's movie only, the store gets the worst values there: matched, correlation and F1 of 0 and new cells of 1.
> 9. **Read beside it, deciding nothing**: two-photon (31 files) and camera voltage (7) alone, the two d001559 files listed, a table per lab, the noise of the traces against the truth (new), and the cell sizes of [a list of settings] as settings the store never saw.
> 10. The paper says that the test half was looked at twice, once for TX-R and once for this.
> - Hypothesis: 20x passes (70%). On the 19 recordings all nine medians have the lower end of their interval above the floor, the closest being matched cells of Suite2p (+0.005, floor -0.02). Main risk: the seven camera voltage files, which have no counterpart among the 19.

Added at 16:24, before the freeze:

> - **11a.** Where the reference has an accepted cell, an undefined value of the store counts as the worst, 0, for correlation, F1 and the fixed masks. Until now a store that matches no cell was left out there and so read more gently than one whose analysis crashed. This can only hurt the store.
> - **11b.** When only one of the two second recordings has a value, d is taken against that one.

Forecast of 27 December, 21:24, and its change of 28 December, 02:13, both before anything could be read:

> - 20x passes: 70%. 40x passes after it: 45%. Two-photon alone at 20x: 80%. Camera voltage alone: 10%. The most likely clause to fail is matched cells of CaImAn.
> - The order is fixed: 20x is the claim, 40x is read only when 20x has passed, every reading is reported, and the paper says how many there were.
> - **Forecast for the look, changed before anything of it can be read**: 20x 70% as before, 40x 30% (it was 45%).

## The freeze (28 December 2026, 02:05)

`frozen.sha256` in this folder lists the scripts, the C sources and the program. `make check` compares them. The recordings ran on Kaggle, and three scripts that only sent files there and fetched the results are not in this repository. The lists of files with their settings are in `benchmark/recordings.tsv`. `make look` does the same steps on one machine.

## What came out (28 December 2026, 04:20, by a script and read once)

**20 times passes all ten conditions. 40 times fails three.** The full output is `results/look/verdict.txt`. No program crashed and every file reached both sizes. The script that fetches the results was stopped once by a restart of its server, before a verdict existed, and was started again unchanged. Two further programs, written from the rule alone, give the same verdict.

Two-photon alone (31 recordings) and camera voltage alone (7) both fail at 20 times on the lower end of CaImAn's cells found again. They were planned as readings beside the verdict and decide nothing.

## A fault found after it (28 December 2026, 12:38)

The noise drawn for the second recordings is too strong on 17 of the 40 recordings when it is summed over 8 by 8 pixels, about the size of a cell. The rule is too lenient on those. A second reading with corrected noise has its own rule, written before it ran, and joins this folder when it has been read.
