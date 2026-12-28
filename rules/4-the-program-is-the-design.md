# Does the C program compute the design?

The store was designed in NumPy and written in C. This rule had to hold before the one run could start. An earlier form of clause D, without an allowance for chance, had failed three times, and the rule says so itself. N20 is a file 20 times smaller than raw.

Rule written 27 December 2026, about 21:00, before any analysis had seen a file of the repaired program:

> Step 2e as a whole again, on the 19 recordings, 20x and 40x. Four clauses, each for one question. **The C program is the design, and the look starts, only if all four hold.**
> - **A, does the code compute the design.** nbl_ref.py (the prototype in numpy, with the seed, steps and unit read from the C file) and the C file agree within 1 count on 99.9% of the values of every recording at 20x. Under the mark, the same once more with the C program's component numbers handed over: at 99.9% then, what was left were ties. And the fast and the slow program write the same files, 19 of 19 at both sizes.
> - **B, the clauses of point 2 that need no prototype.** Every file at least 20 (40) times smaller on disk, smallest share at 20x 0.65 or more, this server writes the same files and decodes the same movies as Kaggle, 19 of 19.
> - **C, does the analysis see a difference between code and design.** The nine medians of d of the C files at 20x against those of nbl_ref.py's movies with the same offsets, none lower by more than its floor. Point 2 with the chance of the offsets taken out.
> - **D, are the C program's offsets as good as the prototype's.** Suite2p and fixed masks, means over four draws of each as in rule 2e-c. A measure fails when the C program's mean is lower by more than the floor **and** by more than twice the standard error that the spread of the draws gives.
> - What changed against rule 2e-c, and why: 2e-c had no allowance for chance. The spread of its own draws (sd 0.033 and 0.026 on new cells) makes two equal programs fail it about one time in five, and the prototype's draws 0 and 2 miss it against their own mean. The faulty program fails D as well (-0.049, standard error 0.021, 2.3 times), so D would have stopped it too. This is a softer clause than the one that failed three times, written after those failures and after the fault was found, and the paper's methods will say so.
> - Hypothesis: A 90%, B 95%, C 85%, D 90%, all four 70%.
> - No test file is read before that. The decision is made by a script that is hashed here before the kernels have finished.

Clause A made precise at 21:24, before any result was seen:

> - **Clause A from now on:** the mark stays at 99.9% within 1 count. A recording under it gets the components handed over, and if it is still under it every stored number (components and curve points). A curve point further than one step from the design's fails the clause.

The first run stopped on one recording, an error in the program was found and repaired, and all 19 ran again. Written 28 December 2026, 00:35, before the second run:

> - The four clauses of rule 2e-e as they stand, on all 19 recordings at 20x and 40x. No mark is softer. Clause D is still the softer one of the evening before.
> - **Still pixels, made precise.** The C program leaves them out of filters, bands, curves and edges and gives them back exactly. That was decided in cycle 101, because the prototype loses 8% of the noise beside a still strip, and it is in FORMAT.md. The prototype has no such rule, so for the three recordings there are two references:
>   - **Clause A** compares with the numpy design that treats still pixels as FORMAT.md says. I write it from the document and not from nbl.c. Same mark, same hand-over. The value against the prototype without that rule is printed beside it.
>   - **Clause C** keeps the prototype as it was, still pixels in the bands. So whatever the deliberate change does to an analysis counts against the C program. Clause D compares with the prototype's own draws anyway.
> - Fails A on a recording with still pixels: code and document disagree, no look.
> - Hypotheses: A 85%, B 95%, C 85%, D 90%, all four 65%.
>

## What came out (28 December 2026, 02:05, by a script)

All four clauses hold. Every file of the 19 recordings was the same on two machines at both sizes, and the smallest share at 20 times was 0.824.
