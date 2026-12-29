# The rules, as they were written before each run

Each file quotes a rule word for word from the lab's journal, with its date, and then says what came out. Square brackets stand where the journal names a file that is not in this repository, or where words are left out. Lines on where the lab kept its files and when its machines started are left out.

| File | Question | Answer |
|---|---|---|
| `1-first-store.md` | Does the store that keeps only the cells pass the fair rule? | No, one of ten conditions fails |
| `2-choice-of-the-store.md` | Which of two later stores goes on? | The one called T3 |
| `3-larger-sizes.md` | Which sizes may the one run read? | 20 and 40 times |
| `4-the-program-is-the-design.md` | Does the C program compute the design? | Yes, after two repairs |
| `5-the-one-look.md` | Does it pass on the 40 test recordings? | Yes at 20 times, no at 40 |
| `6-lossless.md` | Is the lossless codec smaller than the best of eight, and faster? | No, about the size of JPEG XL. Yes, faster |
| `7-corrected-look.md` | Does it still pass with the noise corrected? | Yes at 20 times, and the nine measures at 10 |
| `8-codecs-of-today.md` | Do the Anscombe codec and x265 pass? | The Anscombe codec meets the nine measures at 4.5 times, x265 fails five of them at 20 |

`frozen.sha256` lists the files of the first look and `frozen-corrected.sha256` those of the corrected one.

## Reading the journal results

The fixed benchmark was used for the first store, then for the second
store with the first noise estimate, then again with the correction.
Rules 2–5 cover the choice and first test of the second store.
Rule 7 retained the codec and test seeds and changed the noise estimate.
The validation readings in Table 4 use the correction too. Only the earlier
test included 40×. The corrected test reached the nine analysis limits
at 10× and 20×. Only 20× met the original size requirement.

**Note on the 28 December rule.** [Rule 7](7-corrected-look.md) preserves
the original claim that the corrected yardstick “errs on the strict side”.
The revised Methods qualify that claim. Shared variation can affect the
reference and store comparisons differently, so the remaining dependence
does not guarantee a stricter test for every measure.

At overlap 0.5, an exploratory change, both recovery measures missed
at 20×. The seven camera recordings also missed CaImAn recovery and
new cells at 0.8. The partly real comparison in S8 uses medians for
calibration, whereas the store is judged by the lower interval endpoints.

The lab's test and validation manifests are `look2.sha256` and
`pl.sha256`, respectively, with their original paths. For local checks
`make frozen` uses repository paths. Only the local digest for
`analysis/twin_noise.py` changed to cover the revised docstring. The lab
manifests retain the original digest and the executable code is unchanged. The original
noise generator and pipeline moved to `analysis/historical/`. The test
driver is `one_test.py` and validation uses `one.py`, which also accepts
40 and 80. The [map](../results/MAP.md) gives inputs and commands.
