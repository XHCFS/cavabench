#!/bin/bash
# pipe.sh on one recording with its log in ROOT/ID.log
# ID is the file's name, with _everyN behind it when EVERY=N keeps one frame in N
# keeps the analysis folders, deletes the movies
# usage: test_batch.sh IN.npy ROOT FS TAU
[ $# -eq 4 ] || { sed -n 2,5p "$0"; exit 1; }
ID=$(basename "$1" .npy); [ "${EVERY:-1}" = 1 ] || ID+=_every$EVERY
"$(dirname "$(realpath "$0")")/pipe.sh" "$1" "$2/$ID" $3 $4 > "$2/$ID.log" 2>&1 && grep -q PIPE_DONE "$2/$ID.log" || { echo "$ID pipe failed"; exit 1; }
rm -f "$2/$ID"/*.npy
echo "$ID done"
