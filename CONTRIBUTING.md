# Contributing

## A codec for the leaderboard

1. Tune on `HALF=dev` and `HALF=validation`. Write down what you will run and what counts as a pass before you read a test recording.
2. Run `benchmark/add_codec.sh` on the test half once, with all 40 recordings.
3. Open a pull request with your folder in `results/codecs` and the new table in `README.md`. Say which version of your codec ran, with which commands, and how many times it has read the test half.

A row stands for all 40 recordings. Codecs that fail get a row too.

## A recording

New recordings go into a new version of the benchmark, since the frozen halves never change. A recording needs an open licence, raw 16-bit values, whole frames, and a lab that is not in the other half. Open an issue with its link first.

## Code

- `make check` has to pass. It needs no recording and no network.
- `analysis` and the two lists of hashes in `rules` belong together. The scripts named there are those of the two looks and do not change. A repaired rule gets a file of its own.
- Figures and tables are drawn from `results` by a script with a test that compares the numbers.
- Commits have one line, `component: what it does`.
