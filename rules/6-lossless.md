# The lossless codec on the test half

Rule written 28 December 2026, 07:37, before any test recording was read with it. Gate 2 is the aim the lab had set for the lossless codec.

> - **Why**: the paper gives the lossless codec on the 8 tuning recordings only. Its format is fixed since 26 December and nothing in it is open, so it gets its one run now.
> - **Run**: the frozen program of the look (sha256 6a817a61...) writes each of the 40 original test recordings without a size, a second process decodes it, and the result must be the same file (cmp).
> - **Read**: margin = our ratio over the best of the 8 baselines that returned the file exactly (results/baselines.csv). Gate 2 asks for all 40 bit for bit, a median margin of 1.5 or more with a 95% interval above 1 (gate3b's bootstrap), and a margin above 1 on at least 90%.
> - One run, reported whatever it says, nothing is changed after it.
> - Forecast: 40 of 40 exact 97%. Median margin 1.08, above 1 on 85% of the recordings. So Gate 2 fails on the 1.5, as the noise floor has said since cycle 3.

## What came out (28 December 2026, 07:39)

> - [a file of the lab] (w0.txt, w1.txt, read.py). **40 of 40 come back as the same file.**
> - **Margin over the best exact baseline: median 1.015, 95% interval 0.989 to 1.024, range 0.917 to 1.093, better on 25 of 40.** The gate asks for 1.5, an interval above 1 and 90%. All three fail. My forecast (1.08, better on 85%) was too high, and the 1.09 of the tuning half did not carry over: there four of the eight files are the fly voltage recording and three small fields, where the gain was largest.
> - Our median ratio is 1.871, JPEG XL's 1.835. By lab, median margin: d000168 1.015, d000727 1.029, z8176722 1.049, d000454 0.985, d001559 0.985, **d001565 0.961** (flies, frames of 96 x 64 pixels, 9 of 10 lost). The other losses are vpm556 0.927, SomArchon 0.918, two files of d000727 at 0.948 and 0.983 (a third at 0.996) and one of d001559 at 0.949.

The sizes are `results/lossless_test.csv`.

# Its speed against JPEG XL

Rule written 28 December 2026, 07:45, before the run.

> - **Why**: the paper's new sentence sets 51 million pixels a second of ours (processor time, today) against 1.0 of JPEG XL (wall time, 25 December, under whatever load there was). Two different clocks give no ratio. And JPEG XL has faster settings than the effort 7 of the benchmark, which a reader will ask for.
> - **Run** ([a script of the lab]): the first frames of each of the 40 test recordings, up to 4 million pixels, through our program and through FFmpeg's JPEG XL at efforts 1, 3 and 7 on one thread. Processor time (user and system) of the writing and of the reading process from wait4 for both, input and output are files for both, every round trip compared. Speed = all pixels over all processor time. Nothing is tuned with it.
> - **What the paper then says**: the ratio of the two speeds at effort 7, as "about", with how it was timed. When effort 1 or 3 is within 1% of our size in the median and at least as fast as ours, speed is no advantage and the abstract does not claim it.
> - Forecast: 40 times the writing speed of effort 7. Effort 3 is 3% larger and ten times slower than ours, effort 1 is 8% larger and as fast as ours.

## What came out (28 December 2026, 07:50)

> - [a file of the lab] (speed.py, speed2.py, read.py). Every round trip was exact. Million pixels per second of processor time, all pixels over all time:
>   | | write | read | size over ours, median |
>   |---|---|---|---|
>   | ours, 40 whole files | 50.1 | 45.3 | 1 |
>   | ours on the 35 whole files up to 260 MB | 45.6 | 38.9 | 1 |
>   | JPEG XL effort 1, the same 35 | 17.0 | 21.1 | 1.028 |
>   | ours, first 4 million pixels of all 40 | 17.1 | 38.2 | 1 |
>   | JPEG XL effort 1, the same pieces | 11.8 | 14.6 | 1.024 |
>   | JPEG XL effort 3, the same pieces | 8.1 | 8.3 | 1.034 |
>   | JPEG XL effort 7, the same pieces | 0.91 | 6.2 | 1.008 |
> - **By the rule** the paper may claim speed: no setting is within 1% of our size and as fast. Effort 7 is 55 times slower at writing and 7 times at reading. But effort 1 gives files only 3% larger and is 2.7 times slower on whole files, 1.5 times on short ones. So the first wording of the abstract today, "about 50 times its writing speed", would have been true and misleading. It says now "faster than JPEG XL's fastest setting", and the text gives both settings.
> - **What was changed after the rule was written**: the rule asked for pieces only. The first lines showed that our program does part of its work once per file, so whole files were added for ours and for effort 1, and one whole recording for effort 7 (writing the same as on the piece, 0.98, reading 1.15 times as fast). The pieces are reported beside them and give the same order.
