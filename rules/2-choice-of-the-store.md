# Which of two stores goes on, on 19 recordings neither had seen

Rule written 27 December 2026, 06:47, before any pixel of the 19 was read. T1 and T3 are two versions of a store that keeps every value with a coarse step. T3 became the second store of the paper. TX-V is the name of the plan and step 2c a comparison before this one, which T3 had failed.

> ### Step 2d: T1 or T3, decided on recordings neither has seen (rule written 06:47 by the server clock, before any pixel of them was read)
> - Why there is a second comparison after a rule that said "one try". T3 failed step 2c on a clause that rewards losing cells. Reading the same files again under a kinder clause would be choosing the rule after the result. So the failure stays, neither store is changed ([their two programs]), and the question goes to new data under a rule that treats both alike. It is the last comparison: what it says is done, also if it says T1 or neither.
> - Recordings, chosen from file headers only: every dandiset of a probe of 18 that opened within its time limit, holds a raw 16-bit two-photon movie of more than 400 frames and is not from a lab of the test half, plus the other macaques of 000347 and the miniscope files of 001861. Per dandiset the first file in path order of each of the first two animals. 19 recordings from 11 dandisets, 9 of them from labs new to the benchmark: 000223 (Hierlemann), 000249 (Froemke), 000289 (Wilson), 000402 (MICrONS), 000691 (Fee), 000951 (Murthy, Pillow), 001170 (Reimer, Arenkiel), 001462 and 001861 (Kitamura), 002021 (Zeiger), all CC-BY-4.0. They join the tuning half of benchmark v2 and can never be test files.
> - 27 of the 40 test files have signals of under 3 frames (fs x tau), the stores' hard case. To have that here too, the first recording of a source keeps every frame and the second keeps one frame in k, the smallest k that brings fs x tau under 3. Of the three sources with one recording 000223 and 000402 are thinned and 000691 is not (its chunks hold 1200 frames of 808 x 608). tau by the table of the test files: GCaMP6f 0.7, GCaMP6s 1.25, GCaMP7f 0.1587, jRGECO1a 0.5627, not stated 1. That makes 11 of 19 under 3. The first 1000 frames after thinning, at most 2^28 pixels, whole frames, the middle plane of 000289's volumes.
> - Both stores run at 20x in the same kernel on the same A1, against the same two second recordings (seeds 11 and 12), with Suite2p and CaImAn as always (pipe.sh runs both, the stores are byte-equal copies).
> - The gate needs, for each of the nine measures, about 27 of 40 files at or above the floor (that is where the lower end of a median's 95% interval clears it). So:
>   1. For each store and measure: the share of files whose d (gate3b.py, against the mean of the two second recordings) is at or above the floor. Files without a d are left out, as in the gate. A measure with fewer than 5 defined files for either store is listed and not used.
>   2. A store is as good as its smallest share. The larger one is the design. On a tie the next smallest decides, and if all are equal it is T1.
>   3. **If the winner's smallest share is under 0.65, the one look at the test half is not taken.** The gate would most likely fail there too, and the campaign goes back to the design with these 19 files as new tuning data.
> - Hypothesis: T3 wins (75%), and its smallest share reaches 0.65 (45%). Weakest measure of T3: new cells of Suite2p or matched cells of CaImAn. Of T1: matched cells of Suite2p.
> - Left out before any pixel was read, by the size in the header: the second animal of 000223 (sub-2610, 1800 x 1024 x 1024 would not fit a kernel). So that lab gives one recording, and there are 19 and not 20.

Made stricter at 07:11, before any result was fetched:

> - [A review] of verdict2d.py found two ways for a store to win by failing. Both are real, I ran them:
>   1. A store that loses every cell of a file has no trace correlation and no F1 there, and the file was left out for that store only. **Now such a file counts as below the floor wherever a second recording has a value.** This is the effect that spoiled clause (c) of step 2c.
>   2. A store that misses 20x on a file is read as exact there, as the gate does it, and exact counts as perfect. The gate also asks for a median of 20x, my program did not. **Now a store whose median size over the 19 files is under 20x cannot win.**
> - Neither change names a store, but the first will cost T1 more, since T1 lost every cell of two development files. So the first version is kept (verdict2d_first.py, 80d2f61d) and run beside the new one. **The new one decides**, and if the two name different designs that is said here.
> - New program: [a file of the lab], sha256 starts 8e4ea0b68ddd3503, its test chk_verdict2d.py 7a5bcd10 with both cases added.

## What came out (27 December 2026, 11:11)

> - verdict2d.py 8e4ea0b6 on all 19 recordings, every script of e101.sha256 unchanged, output in [a file of the lab]. Share of files at or above the floor:
>   | | s2p matched | s2p new | s2p corr | s2p F1 | cm matched | cm new | cm corr | cm F1 | fixed masks |
>   |---|---|---|---|---|---|---|---|---|---|
>   | files | 16 | 16 | 14 | 14 | 17 | 17 | 15 | 15 | 16 |
>   | T1 | 0.812 | 0.938 | 0.857 | 0.714 | 0.706 | 0.706 | 0.933 | 0.933 | 1.000 |
>   | **T3** | 1.000 | 1.000 | 1.000 | 1.000 | 0.882 | **0.824** | 1.000 | 1.000 | 1.000 |
> - **T3 is the design. Its smallest share is 0.824 (new cells of CaImAn), the rule asks for 0.65.** T1's is 0.706. All 19 files are at 20x or more with both, the median is 20.06x for T3.
