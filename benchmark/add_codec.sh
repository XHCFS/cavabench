#!/bin/bash
# measures a codec of yours on the benchmark and puts it on the leaderboard
# ENC and DEC are shell commands, {in} and {out} stand for the file to read and the file to write, {size} for the size asked for
#   ENC reads a movie in {in}, a .npy of frames x height x width in 16 bits, and writes your file
#   DEC reads that file in another process and writes the movie as .npy with the same shape and type
#   both run in another folder, so programs and files of yours need full paths
# lossless: benchmark/add_codec.sh NAME DATA lossless ENC DEC
#   each of the 40 test recordings has to come back as it was
# lossy:    benchmark/add_codec.sh NAME DATA SIZE ENC DEC
#   the fair rule on the 40 test recordings, with Suite2p and CaImAn, for days on one core
#   SIZE is how many times smaller than raw every file has to be, 1 for a codec that has no such setting
#   a recording that misses SIZE counts as stored exactly by the program of the paper
#   needs that program, make tool builds it
# ONLY=part of a name    takes the recordings that have it, and leaves the leaderboard alone
# HALF=validation        takes the recordings for tuning in place of the test half, and leaves the leaderboard alone
# NOISE=first            draws the noise of the first look, which is too strong in places, and leaves the leaderboard alone
# RUNS=folder            where the analyses go, runs when not set, one that is finished is not run again
[ $# -eq 5 ] || { sed -n '2,/^# RUNS/p' "$0"; exit 1; }
set -e -o pipefail
NAME=$1 SIZE=$3; export ENC=$4 DEC=$5
[[ $NAME =~ ^[A-Za-z0-9._-]+$ ]] || { echo "a name has letters, digits, dots, dashes and underscores"; exit 1; }
[[ $SIZE = lossless || $SIZE =~ ^[0-9]+$ ]] || { echo "SIZE is lossless or a whole number"; exit 1; }
DATA=$(realpath "$2") HERE=$(dirname "$(realpath "$0")")/..
RUNS=$(realpath -m "${RUNS:-$HERE/runs}")/$NAME HALF=${HALF:-test} NOISE=${NOISE:-corrected} OUT=results/codecs/$NAME
. "$HERE/analysis/python.sh"
cd "$HERE"
mkdir -p "$RUNS"
if [ -z "$ONLY" ] && [ "$HALF" = test ] && [ "$NOISE" = corrected ]; then mkdir -p "$OUT"; else OUT=$RUNS; fi
list=$("$PY" benchmark/settings.py "$HALF" "$ONLY")
if [ "$SIZE" = lossless ]; then
  echo "file,raw_bytes,comp_bytes,exact" > "$RUNS/lossless.csv"
  while read -r file fs tau; do
    "$PY" benchmark/run_codec.py "$DATA/$HALF/$file.npy" "$RUNS/packed"
    "$PY" benchmark/run_codec.py -d "$RUNS/packed" "$RUNS/back.npy"
    exact=$(cmp -s "$DATA/$HALF/$file.npy" "$RUNS/back.npy" && echo True || "$PY" benchmark/run_codec.py -c "$DATA/$HALF/$file.npy" "$RUNS/back.npy")
    echo "$(basename "$file"),$(stat -c %s "$DATA/$HALF/$file.npy"),$(stat -c %s "$RUNS/packed"),$exact" | tee -a "$RUNS/lossless.csv"
    rm -f "$RUNS/packed" "$RUNS/back.npy"
  done <<< "$list"
  [ "$OUT" = "$RUNS" ] || cp "$RUNS/lossless.csv" "$OUT/"
else
  [ -x analysis/nbl ] || { echo "analysis/nbl is missing, run make tool first"; exit 1; }
  # the noise draws of the published run on the test half, so that every codec stores the same movies
  [ "$HALF" != test ] || export SEEDS="21 22"
  # a finished recording is not run again, so its log has to come from the same commands
  mkdir -p "$RUNS/N$SIZE"
  said=$(cat "$RUNS/N$SIZE/commands" 2> /dev/null || true)
  [ -z "$said" ] || [ "$said" = "$ENC"$'\n'"$DEC" ] || { echo "$RUNS/N$SIZE is from other commands, remove it or give the codec another name"; exit 1; }
  printf '%s\n' "$ENC" "$DEC" > "$RUNS/N$SIZE/commands"
  # the frozen scripts call the program beside them, so they get a folder in which it is your codec
  # the exact copy that they also ask for is made by the program of the paper
  rm -rf "$RUNS/scripts"; cp -r analysis "$RUNS/scripts"
  # only the noise, the corrected pipe.sh stores with one.py and not with a codec of yours
  cp analysis/historical/pipe.sh "$RUNS/scripts/"
  [ "$NOISE" != first ] || cp analysis/historical/twin_noise.py "$RUNS/scripts/"
  mv "$RUNS/scripts/nbl" "$RUNS/scripts/lossless"
  printf '#!/bin/bash\nexec "%s" "%s" "$@"\n' "$PY" "$PWD/benchmark/run_codec.py" > "$RUNS/scripts/nbl"
  chmod +x "$RUNS/scripts/nbl"
  NOISE=$NOISE SCRIPTS="$RUNS/scripts" RUNGS=$SIZE analysis/run.sh "$DATA" "$HALF" "$RUNS/N$SIZE" "$ONLY"
  [ -n "$CM_PY" ] || { echo "without CM_PY there is no CaImAn and no verdict, the logs are in $RUNS/N$SIZE"; exit; }
  cut -d' ' -f1 <<< "$list" | sed 's|.*/||' > "$RUNS/names.txt"
  "$PY" analysis/metrics_tsv.py "$RUNS/N$SIZE" "$RUNS/names.txt" "$OUT/m_N$SIZE.tsv" "$OUT/r_N$SIZE.tsv" "N$SIZE"
  "$PY" analysis/gate3b.py "$OUT/m_N$SIZE.tsv" "$OUT/r_N$SIZE.tsv" "$SIZE"
fi
[ "$OUT" = "$RUNS" ] || "$PY" benchmark/leaderboard.py README.md
