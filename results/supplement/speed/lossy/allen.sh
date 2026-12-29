#!/bin/bash
# three runs of the Allen tuning recording at 20 times
# the binary sha256 starts 6a817a61, the run wrote /home/lab/tmp/h2v/allen.txt
W=/home/lab/tmp/h2v; mkdir -p $W; cp /home/lab/tmp/e103/pl11/nbl $W/nbl; sha256sum $W/nbl | cut -c1-16
F=/home/lab/work/data/bench/dev/d000728_509522931.npy; : > $W/allen.txt
for i in 1 2 3; do l=$(cut -d' ' -f1 /proc/loadavg); $W/nbl $F $W/a.nbl 20 > $W/e; $W/nbl -d $W/a.nbl $W/a.npy > $W/d; echo "load $l"; cat $W/e $W/d; done | tee $W/allen.txt; sha256sum $W/a.nbl $W/a.npy | cut -c1-16; rm $W/a.npy; free -m | head -2
