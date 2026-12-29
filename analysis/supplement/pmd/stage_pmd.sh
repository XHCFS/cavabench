#!/bin/bash
# the movies PMD made of the 40 test recordings, from the kernels that made them into private data sets, then their analysis
# list t0 and t1 on .kaggle4, t2 to t4 on .kaggle3, where the analyses of A1 to B2 are kept
# a list whose folders are not all there is not started
# usage: stage_pmd.sh   run once all three kernels have ended
cd "$(dirname "$(realpath "$0")")" || exit 1
(set -o noclobber; : > lock) 2> /dev/null || { echo "started before"; exit 1; }
K=/home/lab/venv/bin/kaggle; P="/home/lab/venv/bin/python -B"; L=/home/lab/tmp/e103/look
say() { echo "$(date +%T) $*"; }
ended() { KAGGLE_CONFIG_DIR=/home/lab/$1 timeout 60 $K kernels status $2 2>&1 | grep -qE 'COMPLETE|ERROR|CANCEL'; }
for w in ".kaggle4 <account>/lab96-e115pmd" ".kaggle4 <account>/lab96-e116pmdb" ".kaggle3 <account>/lab96-e116pmdc"; do
  until ended $w; do [ $SECONDS -lt 43200 ] || { say "gave up waiting for $w"; exit 1; }; sleep 300; done; say "ended $w"
done
# get ACCOUNT KERNEL NAME PATTERN
get() { for try in 1 2 3; do KAGGLE_CONFIG_DIR=/home/lab/$1 timeout 1200 $K kernels output $2 -o -q -p got --file-pattern "$3\.dec/$4" > get.log 2>&1 && return; sleep 60; done; say "fetch $3: $(tail -1 get.log | cut -c1-200)"; return 1; }
for i in 0 1 2 3 4; do
  a=.kaggle3; u='<account>'; [ $i -lt 2 ] && { a=.kaggle4; u='<account>'; }
  rm -rf got; t=$SECONDS
  until [ "$(du -sm /home/lab | cut -f1)" -lt 38000 ]; do [ $((SECONDS - t)) -lt 7200 ] || { say "t$i: disk too full"; exit 1; }; sleep 60; done
  mkdir got; names=$(awk '{sub(/\.npy$/, "", $1); print $1}' $L/t$i.txt); ok=1
  for n in $names; do
    case $n in
      d001559*1rr4pt0) get .kaggle3 '<account>/lab96-e116pmdc' $n '' ;;
      *) get .kaggle4 '<account>/lab96-e115pmd' $n '' ;;
    esac || ok=0
    d=$(find got -type d -name "$n.dec"); [ -f "$d/A1.sha256" ] || [[ $n = *q6a_cell3 ]] || { say "t$i: no folder for $n"; ok=0; }
    say "t$i $n: $(cd "$d" 2> /dev/null && ls *.npy.zst 2> /dev/null | tr '\n' ' ')"
    # only q6a_cell3 may end without a movie, and 31 ran out of memory twice on three others, by the rule they are named as missing
    case $n in
      *q6a_cell3) ;;
      *q6a_cell2|*q6a_cell4|d001559*1rr4pt0) [ -f "$d/N30.npy.zst" ] || { say "t$i: 30 of $n is missing"; ok=0; } ;;
      *) { [ -f "$d/N30.npy.zst" ] && [ -f "$d/N31.npy.zst" ]; } || { say "t$i: a movie of $n is missing"; ok=0; } ;;
    esac
  done
  [ $ok = 1 ] || { say "t$i NOT staged"; continue; }
  find got -name '*.log' -delete; du -sm got | sed 's/^/MB /'
  echo '{"title": "lab96-pmd40-'$i'", "id": "'$u'/lab96-pmd40-'$i'", "licenses": [{"name": "other"}]}' > got/dataset-metadata.json
  export KAGGLE_CONFIG_DIR=/home/lab/$a
  timeout 3000 $K datasets create -q -p got --dir-mode tar > push/data$i.log 2>&1 || { say "t$i data: $(tail -1 push/data$i.log | cut -c1-200)"; continue; }
  for j in $(seq 60); do timeout 60 $K datasets status $u/lab96-pmd40-$i 2>&1 | grep -q '^ready' && break; sleep 30; done
  [ $j -lt 60 ] || { say "t$i: the data set never got ready"; continue; }
  while [ $SECONDS -lt 57600 ]; do
    (cd /home/lab/tmp/e115 && grep ' pnpl/' pmd40.sha256 | sed 's| pnpl/| /home/lab/tmp/e112/pnpl/|' | sha256sum --quiet -c) || { say "the analysis changed since the freeze"; exit 1; }
    PIPE=/home/lab/tmp/e112/pnpl RUNGS="30 31 32" SEEDS="21 22" timeout 300 $P /home/lab/work/tools/kag.py push lab96-e119p$i lab96-t1,lab96-t2,lab96-t3,lab96-t4,lab96-pmd40-$i $L/t$i.txt 2 lab96-e110n$i > push/p$i.log 2>&1 && { say "p$i pushed on $a"; rm -rf got; break; }
    grep -qi "session count" push/p$i.log || { say "p$i: $(tail -1 push/p$i.log | cut -c1-200)"; break; }
    sleep 120
  done
done
say STAGE_DONE
