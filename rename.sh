#!/bin/sh
# gives the benchmark or the tool another name everywhere, the names of today are in NAMES
# usage: ./rename.sh BENCH=newname BENCH_TITLE=NewName TOOL=newtool OWNER=newowner   any of them
set -e
cd "$(dirname "$0")"
[ $# -gt 0 ] || { sed -n '2,/^# usage/p' "$0"; exit 1; }
for a in "$@"; do
  k=${a%%=*} new=${a#*=}
  old=$(sed -n "s/^$k=//p" NAMES)
  [ -n "$old" ] && [ -n "$new" ] || { echo "$k is not in NAMES or has no new name"; exit 1; }
  # the rules quote the journal and the licence is not ours to edit
  git grep -lIF -- "$old" -- . ':!rules' ':!LICENSE' | while read -r f; do sed -i "s/$old/$new/g" "$f"; done
  echo "$k: $old is $new now"
done
echo "draw the banner again: make banner"
