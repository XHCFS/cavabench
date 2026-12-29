# The second store on the test half again, with corrected noise

The first look (`5-the-one-look.md`) rests on second recordings whose noise is too strong on 17 of the 40 recordings. This file quotes how that was found, the rule of the second look, and what came out. 12:40 is before the run.

## The fault, measured (28 December 2026, 12:38)

> - [a file of the lab] (yard.py, tested on made-up movies). Variance of the drawn noise over the recording's own, median block of each recording:
>   | block | median over 40 | range | above 1.10 |
>   |---|---|---|---|
>   | 1 pixel | 1.002 | 0.997 to 1.012 | 0 |
>   | 4 pixels | 1.014 | 0.970 to 1.655 | 16 |
>   | 8 pixels, a cell | **1.069** | 0.974 to 2.490 | **17** |
>   | 16 pixels | 1.150 | 0.972 to 3.504 | 21 |
> - The 17 are all ten of 001565, 000454 rbp4, five of the six Q6A cells and SomArchon. Forecast missed: I had said 1.00 to 1.05 and at most five recordings.
> - **Checked on drawn halves themselves**: on 001565 sub-03 the noise of A1 and A2 correlates by -0.28 in sums over 8 pixels and -0.37 over 16, where data fission promises 0.
> - **Reason**: twin_noise.py takes one spectrum for the whole frame. In a few places the frame flickers or moves or a cell is fast, this fills the low spatial frequencies, and the drawn noise then has them everywhere. Pixel by pixel all is right, which is why the check it prints (neighbours and pixel sd) never showed it.
> - **What it does**: a simulated second recording is less like the first than a real one, so the store has it too easy on these 17. The bound for traces is x / 2, so 0.15 to 0.75 there, as large as the margins. This touches the main claim of the preprint.
> - **First look at how much hangs on it** (no plan, from the look's tables): at 20 times the 23 recordings with the right noise meet 8 of the nine measures. CaImAn's cells found again have a median of +0.11 and a lower end of -0.028 where -0.02 is allowed. So the claim does not rest on the 17, but it is close on that measure with half the recordings.

## The rule (28 December 2026, 12:40, before the run on the test half)

> - **The repair** (analysis/local_noise.py): the variance of a pixel from third differences, the correlation of pixels from blocks of 16 by 16 with every pixel over its own sd, the median block counts, what pixels 6 to 8 apart share is taken off, beyond 5 pixels nothing. What this leaves out (flicker, movement, fast cells) stays in both halves and makes them more alike than two recordings are. **So the new yardstick errs on the strict side where the old one erred on the lenient side.** On tuning recordings and on sub-03 the halves share -0.05 to +0.07 at 8 pixels.
> - **What runs**: the frozen pipeline of the look with this noise, the same seeds, the same 40 recordings, our store unchanged (the same nbl) at 20 and at 10 times, and beside it 2, 3, 20.0 and 20.00, the codecs of the second run (20.00 is x265 on the values). Suite2p, CaImAn and fixed masks as before. The lists of recordings are those of the look.
> - **Checked before any analysis is read**: the `halves` lines. The median block of no recording is below -0.10 at 8 pixels for A1 and A2 or B1 and B2. A recording that is below is named and the noise there is still too strong. The step of 3 is 0.48 to 0.52, the x265 files are 20.0 to 20.5 times smaller or their log says why.
> - **Read** with the ten conditions of the look, over all 40 recordings.
> - **What the paper then says**, whatever comes out:
>   - Our store meets all ten at 20 times: the claim stands under both yardsticks. The paper gives the corrected look as the main table, says that the first look had too strong a noise on 17 recordings and passed as well.
>   - It misses something at 20 and meets all ten at 10: the abstract claims 10 times. It says that 20 times passed the planned look and failed the stricter one, and in which measure.
>   - It misses something at both: the abstract says that the store met the ten conditions only with the first noise and names what it missed with the second.
>   - The codecs are read with the same table, in the paper beside ours.
> - **This is a second look at the test half.** It is made because the yardstick was wrong, not because a result was unwelcome (the first look had passed), and nothing about the store changes. The paper says so.
> - Forecast: all ten at 20 times 50%, at 10 times 70%. The measure most at risk is CaImAn's cells found again. The Anscombe codec with the right gain passes its nine 65%, x265 fails 90%.

`frozen-corrected.sha256` lists the files of `analysis`. `one.py` there accepts 40 and 80 times for validation. The test uses the original `one_test.py`.

## A check failed before any analysis was read (17:13)

> - 40 of 40 recordings complete, no crash of any program. The reader stopped as it was built to, because one check fails. What was looked at to understand it: the store logs, the `halves` lines and the recordings, no line of an analysis.
> - **Halves at 8 pixels, what the rule asks**: the lower of both pairs has a median of +0.017, range -0.032 to +0.243. None is below -0.10. With the first noise this was as low as -0.28.
> - **Our store**: 20.00 to 20.02 and 10.00 times on all 40. x265: 20.00 to 20.20 times on all 40.
> - **The check that fails: the step of store 3 is 0.653 on z8176722_somarchon**, 0.48 to 0.52 is asked for. On the other 39 it is 0.500 to 0.514.
>   - Reason ([a file of the lab]): the noise of A1 is 2.9 counts there and the values are whole numbers. A step of 1.5 counts cannot be hit on whole numbers, on made-up data it measures 0.67 at 3 counts and 0.50 from 8 counts on. So the store does what it was built to do, and my check did not think of it. The second run of the codecs (first noise) has the same 0.654 there.
>   - **What is done**: store 3 is a codec beside ours, our store's verdict does not hang on it. 3 is read twice, as it ran, and with this recording as the exact movie, since the only finer whole step is one count, which loses nothing. The second way is the best 3 could be. Its verdict is what holds both ways, and when the two differ the paper says so. The rule let nothing be read when a store fails its check, so this is a departure from it, made before the reading.
> - **Named beside it: d001559_20250531T144231_obj-1rr4pt0** shares -0.49 at 4 pixels, +0.24 at 8 and +0.75 at 16. It was made with the laser blocked, and what differs from frame to frame is a stripe pattern over the whole frame (every pixel goes with the one 2 rows below at -0.93, with the one 4 rows below at +0.95, [a file of the lab]). No model of noise that ends after 5 pixels can draw that. In the first look no program found a cell there and it entered none of the nine measures. If it does now, the verdict is also given without it.

## What came out (17:14)

**20 times passes all ten conditions again, and so do the nine measures at 10 times.** The full output is `results/look_corrected/verdict.txt`.

> - [a file of the lab]. **By the rule: the claim stands at 20 times under both yardsticks.** The paper gives this run as the main table and says that the first one had too strong a noise on 17 recordings and passed as well.
>   | all 40, median d with its interval | our store 20x | our store 10x | Anscombe codec, fitted gain | steps of half the noise | x265 on values, 20x | x265 on the transform, 20x |
>   |---|---|---|---|---|---|---|
>   | CaImAn, cells again | 0.000 [0.000, 0.250] | 0.097 [0.000, 0.250] | 0.000 [0.000, 0.098] | 0.250 [0.083, 0.417] | 0.000 [-0.000, 0.000] | 0.000 [0.000, 0.132] |
>   | CaImAn, new cells | 0.250 [0.104, 0.424] | 0.259 | 0.125 [0.000, 0.333] | 0.300 | **-0.118 [-0.375, 0.000]** | **0.000 [-0.250, 0.028]** |
>   | CaImAn, traces | 0.193 [0.092, 0.275] | 0.202 | 0.209 | 0.208 | 0.163 | 0.140 |
>   | CaImAn, events | 0.177 [0.151, 0.249] | 0.237 | 0.272 | 0.314 | 0.165 | 0.120 |
>   | Suite2p, cells again | 0.002 [0.000, 0.103] | 0.153 | 0.005 [-0.014, 0.583] | 0.378 | **0.000 [-0.416, 0.000]** | **0.000 [-0.437, 0.000]** |
>   | Suite2p, new cells | 0.305 [0.144, 0.493] | 0.420 | 0.475 | 0.519 | **-0.658 [-2.361, 0.477]** | **-0.274 [-1.576, 0.444]** |
>   | Suite2p, traces | 0.504 [0.351, 0.723] | 0.577 | 0.524 | 0.639 | **-0.042 [-0.053, 0.315]** | **-0.045 [-0.054, 0.271]** |
>   | Suite2p, events | 0.045 [0.000, 0.178] | 0.123 | 0.099 [0.000, 0.506] | 0.143 | **-0.228 [-0.889, 0.166]** | **-0.310 [-0.889, 0.000]** |
>   | same masks | 0.331 [0.250, 0.824] | 0.374 | 0.348 | 0.383 | 0.129 [-0.005, 0.241] | 0.122 [-0.003, 0.238] |
>   | measures that hold | **9 of 9** | 9 of 9 | 9 of 9 | 9 of 9 | 4 of 9 | 4 of 9 |
>   | median size, on the noisier halves | **20.01** | 10.00 | 4.46 (atlab), 4.50 (dj-photon-codecs) | 3.77 and 3.23 | 20.09 | 20.08 |
> - **What it says beside the best codec of today**: the Anscombe codec meets the rule as well when it is given the right gain, at a median 4.5 times. Our store meets it at 20. x265 at our size fails five of the nine. Against the Anscombe codec our store is a little further from the original in CaImAn's traces (-0.024 [-0.068, -0.016]) and events (-0.105 [-0.162, -0.049]), the other seven differences have intervals that hold 0. That belongs in the text: smaller files, not better ones.
> - **Groups, read beside the verdict**: the 31 two-photon recordings alone meet all nine now (with the first noise CaImAn's cells found again fell short), at 20 and at 10 times. The 7 camera recordings miss CaImAn's cells found again (0.000 [-0.083, 0.167]) and new cells (0.125 [-0.333, 0.336]) at 20 times. Without the nine fly recordings all nine hold.
> - Store 3 passes both ways, as it ran and with somarchon as the exact movie, so the departure of 17:13 changes nothing. The striped recording has a value in two of the nine now, and the verdict of every store of ours is the same without it. For x265 on the values it changes one measure (3 of nine hold in place of 4).
> - **The correction itself**, the same recordings, new less first noise: the median change is 0.000 in five of nine measures and at most 0.090, only CaImAn's traces moved for sure (-0.010 [-0.026, -0.002]), to the strict side as expected. So the fault was real but the verdict never hung on it.
> - Forecasts of 12:40: all ten at 20 times 50% (came), at 10 times 70% (came), the Anscombe codec with the right gain 65% (came), x265 fails 90% (came).

The 31 two-photon recordings in the point on groups are not the group that the rule had named, 001559 stood in place of 000454. With the right group (000168, 000454, 000727 and 001565) all nine hold as well.

## A second program (17:22)

> - A second program ([a file of the lab], its own matching of cells, written from the rule alone) on the outputs of all 40 recordings.  It reads the cells and traces of the two programs and not my tables.
> - Our store at 20 and at 10 times, the Anscombe codec with the fitted gain and the steps of half the noise: **all pass, every condition as in my reading**, and also with 100 other bootstrap draws each. Medians agree to 0.005. x265 was not part of it.
> - So the claim of the preprint now has: the first look (first noise) checked by two programs, the corrected look by one that is not mine.
