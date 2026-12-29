#!/bin/bash
# waits for the runs of cycles 114, 117 and 119, fetches them and starts each frozen reader once, a reading that exists is never made again
# usage: collect.sh draws|fresh|pmd
cd /home/lab/tmp || exit 1
export OMP_NUM_THREADS=1
K=/home/lab/venv/bin/kaggle; P="/home/lab/venv/bin/python -B"
say() { echo "$(date +%T) $*"; }
user() { $P -c "import json;print(json.load(open('/home/lab/$1/kaggle.json'))['username'])"; }
wait_for() { # ACCOUNT KERNEL
  local t=$SECONDS
  until KAGGLE_CONFIG_DIR=/home/lab/$1 timeout 60 $K kernels status "$(user $1)/$2" 2>&1 | grep -qE 'COMPLETE|ERROR|CANCEL'; do [ $((SECONDS - t)) -lt 72000 ] || { say "gave up on $2"; exit 1; }; sleep 300; done; say "ended $2"
}
fetch() { until [ "$(du -sm /home/lab | cut -f1)" -lt 38500 ]; do sleep 60; done; e107/fetch_logs.sh $1 $2 $3/logs; $P e110/read/fetch_cells.py $1 $2 $3/root || { say "fetch of $2 failed"; exit 1; }; }
# the log of every recording goes beside its folder
place() { for d in $1/root/*/; do n=$(basename $d); [ -e $1/root/$n.log ] || cp "$(find $1/logs -name "$n.log" | head -1)" $1/root/ || exit 1; done; }
# reads into a new file and gives it its name when the reader ended well
once() { out=$1; shift; [ -e $out ] && { say "$out exists"; return; }; "$@" > $out.part 2>&1 && mv $out.part $out && say "read $out" || { say "reader stopped, see $out.part"; exit 1; }; }
case $1 in
  draws)
    until grep -q DONE e119/log/a; do sleep 20; done
    place e117/draws; once e117/draws/read.txt $P e117/draws/read_draws.py e117/draws/root ;;
  fresh)
    wait_for .kaggle4 lab96-e114f3; until grep -q DONE e119/log/c; do sleep 20; done
    fetch .kaggle4 lab96-e114f3 e114/f; place e114/f
    once e114/f/read.txt $P e114/read_fresh.py e114/f/root /home/lab/work/helper2/fresh.tsv
    once e114/f/read05.txt $P e115/fair05.py e114/f/root e114/f/root/names.txt ;;
  pmd)
    until grep -qE 'STAGE_DONE|too full|gave up|changed since' e119/stage.log; do sleep 120; done
    [ "$(grep -c ' pushed on ' e119/stage.log)" = 5 ] || { say "not every list was started, see stage.log"; exit 1; }
    mkdir -p e119/pmd
    for i in 0 1 2 3 4; do a=.kaggle3; [ $i -lt 2 ] && a=.kaggle4; wait_for $a lab96-e119p$i; fetch $a lab96-e119p$i e119/pmd; done
    place e119/pmd; awk '{sub(/\.npy$/, "", $1); print $1}' e103/look/t?.txt > e119/pmd/names.txt
    once e119/pmd_read.txt $P e112/t/read_pn.py e119/pmd/root e119/pmd/names.txt 30 31 32 ;;
esac
say COLLECT_DONE
