# The codecs of today under the fair rule

The codecs are not our stores and nothing is tuned on them, so the one-run rule of `5-the-one-look.md` does not bind them. They ran three times on the test half, and each run is quoted here.

## First rule (28 December 2026, 07:28, before the run)

> - **Why**: the paper lists the two Anscombe codecs on the test half and never judges them by the rule there. A reviewer will also ask what an ordinary video codec does at our size.
> - **What runs** ([an earlier form of one.py], everything else is the frozen pipeline of the look):
>   - 1 = the movie both Anscombe codecs give back. They share the levels (steps of half a noise sd) and differ only in the coder, so one analysis stands for both, with two sizes. Checked on a tuning file: 7.2026 and 6.3999, the sizes of [the table of sizes of the lossy codecs].
>   - 20 = x265, preset medium, 12 bits, on the scaled values, at the best quality that is at least 20 times smaller. 20.0 = x265 on the Anscombe levels, where the noise is the same everywhere, which is the better way to use it.
>   - A recording whose noise the package cannot read is kept exactly in 1 by the same coders, a favour to the codecs, and counted.
> - Same A1, A2, B1 and B2 as the look (seeds 21 and 22), with the analyses the look kept.
> - **These are not our stores and nothing is tuned on the result**, so the one look of our store does not bind them. One run, every reading is reported.
> - **Read**: the nine measures as the gate reads them, median and interval over the 40 recordings against the same floors. The clause of 20 times is out of reach for 1 by design and says nothing about its loss. For 20 and 20.0 all ten. Beside it and deciding nothing: the paired difference between our store at 20 times and x265 for every measure.
> - **What the paper may say then**: how many times smaller our store is than the smaller Anscombe codec, when both meet the nine measures, and whether x265 at the same size meets them. When x265 passes as well, the paper says that in the abstract's own words, because then the gain over it is not one of closeness.
> - Forecast: 1 meets all nine 85%. x265 on the values misses at least one 75%, on the levels 65%.

## The first run, read (12:14)

> - [a file of the lab], by the reader written before the result. 40 of 40 complete, no crash, A1 is that of the look.
>   | | measures that hold | fails | size |
>   |---|---|---|---|
>   | the movie of both Anscombe codecs | 6 of 9 | Suite2p's cells again (lower end -0.030), new cells (-0.178), events (-0.164) | 4.2x (atlab), 4.3x (dj-photon-codecs) |
>   | x265 on the values at 20x | 3 of 9 | all but CaImAn's cells again, traces and events | 20.09x |
>   | x265 on Anscombe levels at 20x | 1 of 9 | all but the same masks | 20.09x |
> - **I had forecast 85% that the Anscombe codecs pass, so I looked for the reason before believing it, and found two faults that harm the baselines:**
>   1. The package reads gain and dark level from the movie, and here that movie is A1, a half with twice the noise and some values below zero. From the rise of the pixel noise its steps are a median 0.74 noise sd where the codec promises 0.5, over 0.75 on 19 of 40 and up to 1.78. The four fly recordings on which Suite2p finds 7 to 27 regions instead of 1236 to 2133 have steps of 0.9 to 1.2. So this is a test of the package's estimate on our halves, not of the codec.
>   2. My search for x265's quality stops after ten tries. On 13 of the 80 files it ended at 32 to 63 times (once at 5124 times) and not at 20, although a point at 19.87 lay beside it. That breaks the rule's own words, "the best quality that is at least 20 times smaller".
> - **So none of this goes into the paper as a verdict on these codecs.** It would have been a result in our favour made by our own errors.

The reason given in point 1 was corrected later, see the end of this file.

## Second rule (12:18, before the second run)

> - Program: analysis/one.py, everything else is the frozen pipeline of the look, same A1 to B2 and the analyses the look kept.
> - **2 = the Anscombe codec with the gain and the dark level that we fit to A1** (noise_fit.py, as for our own second recordings). Both packages take these two numbers as parameters, so this is the codec as a lab with a calibrated detector uses it.
> - **3 = the codec's promise taken literally, every pixel in steps of half its own noise sd**, with the same two coders. Why a second form: on the tuning recording tg19_21322 the packages' formula gives steps of 2.0 noise sd even with the right gain, because it is never finer than a third of a photon. 3 says whether rounding at half the noise passes as such, and what it costs. Where the fitted gain is not positive (SomArchon) 2 is the same as 3.
> - **20 = x265 on the values, 20.0 = x265 on the Anscombe transform, not rounded before** (the first run rounded it to half a noise sd first). The search for the quality is repaired, on the tuning recordings it ends at 20.0 to 20.5 times in 6 to 9 tries.
> - **Checked before any analysis is read**: the step of 3 is 0.48 to 0.52 noise sd on all 40, the steps of 2 are listed, every x265 file is 20.0 to 20.5 times smaller or its log says why not. If not, the run is repaired once more and nothing is read.
> - **Read** as the rule of 07:28 says: the nine measures over the 40 recordings against the same floors, for 20 and 20.0 all ten, beside it the paired difference to our store. Also beside it, for every store alike and ours: the same without the nine fly recordings in which Suite2p marks two-pixel regions.
> - **The paper gives the second run** and says in Methods that a first one was repeated and why. The first run's numbers stay here.
> - Forecast: 2 meets all nine 65%, 3 80%. x265 on the values misses at least one 95%, on the transform 90%.

## The second run, read (17:27)

> - [a file of the lab], by the reader written before the result with the one exception of 17:13 (step of store 3 on SomArchon). 40 of 40, no crash.
>   | | first noise | corrected noise |
>   |---|---|---|
>   | Anscombe codec, fitted gain | 8 of 9, misses CaImAn's cells again (0.000 [-0.072, 0.063]) | 9 of 9 |
>   | steps of half the noise | 9 of 9 | 9 of 9 |
>   | x265 on the values, 20x | 3 of 9 | 4 of 9 |
>   | x265 on the transform, 20x | 3 of 9 | 4 of 9 |
>   | our store, 20x | 9 of 9 | 9 of 9 |
> - **What the paper takes**: the corrected noise is the comparison, as the rule of 12:40 says, and there the Anscombe codec passes. The one miss with the first noise stands in Supplementary Note 4, [...]. Forecasts of 12:18: the Anscombe codec passes 65% (did not), steps of half the noise 80% (came), x265 misses 95% and 90% (came).

The third run is that of `7-corrected-look.md`, with the corrected noise. Its tables are in `results/codecs`, those of the second run in `results/historical/codecs_first_noise`.

## A correction (17:29)

> - At 12:14 I wrote that the package's own estimate of the gain harms the Anscombe codec because its steps are a median 0.74 noise sd where 0.5 is promised. **With our fit the steps are coarser still**: a median 0.95 (direct from the rounding error, range 0.50 to 1.96), coarser than with the package's estimate on 28 of the 40 recordings and finer on 7. So the step is not what went wrong in the first run.
> - What stands: with our fit the codec does better than with the package's estimate (first noise: 8 of 9 measures against 6 of 9) and its files are smaller (4.49 against 4.2 times). The paper gives the codec its better result, and now also says that it failed three measures with the package's own estimates. Before, Methods left that out and gave the wrong reason.
> - Why the steps are coarse: the codec's smallest step is 0.306 times the gain. A1 has twice the noise variance, so twice the gain, and in dark pixels the step is 1.41 times coarser against the noise than it is on the recording itself. **So the test on halves is harder on this codec in dark pixels than its use would be.** Steps of half of every pixel's own noise do not have this, and they are in the paper beside it for that reason.
> - On the nine fly recordings Suite2p finds 7 to 3962 regions in the movie of this codec where the original has 1236 to 2558, in every run and with either estimate, and steps of half the noise give nearly the original's number. 
> - **How much smaller is our store, said fairly** (17:31): on the halves that the rule tests, a median 4.5 times against the Anscombe codec. On the recordings themselves, with the package's own estimates ([the table of sizes of the lossy codecs], 36 of 40, four it cannot read), the codec reaches 6.18 with the smaller of its two coders, and 20 times is a median 3.24 times smaller than that [2.76, 4.40]. The paper gives both numbers. Nobody has tested closeness at 6.18 times on the recordings, since no second recording of them exists.
