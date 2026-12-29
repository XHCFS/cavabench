#!/bin/bash
# reads finished runs with the corrected noise: m_*.tsv and r_*.tsv of every size into ROOT, and what gate3b.py says of them
# the first line is the lowest share of noise that two halves of a recording have in common over 8 by 8 pixels
# the rule names every recording below -0.10, the drawn noise is still too strong there
# usage: read.sh ROOT FILES.txt RUNG...   the numbers of one.py
[ $# -ge 3 ] || { sed -n '2,/^# usage/p' "$0"; exit 1; }
set -e -o pipefail
here=$(dirname "$(realpath "$0")") root=$1 files=$2
. "$here/python.sh"
shift 2
low=$(while read -r n; do sed -n "s/^halves .* 8: \([-+.0-9]*\) .*/\1 in $n/p" "$root/$n.log"; done < "$files" | sort -g | sed -n 1p)
[ -n "$low" ] || { echo "no halves line in the logs of $root, these runs are not with the corrected noise"; exit 1; }
echo "noise in common, lowest: $low"
for r; do
  # file names and labels as in results/look_corrected: the stores 20 and 10 are N20 and N10, the codecs keep their number
  case $r in 2|3) n=$r want=N1.$r;; 20.*) n=$r want=N$r;; *) n=N$r want=N$r;; esac
  "$PY" "$here/metrics_tsv.py" "$root" "$files" "$root/m_$n.tsv" "$root/r_$n.tsv" "$want"
  # 2 and 3 are names and no sizes, so only the nine measures count for them
  case $r in 2|3) size=1;; *) size=${r%%.*};; esac
  printf '\nN%s\n' "$r"
  "$PY" "$here/gate3b.py" "$root/m_$n.tsv" "$root/r_$n.tsv" "$size"
  # a recording that misses its size is read as stored exactly, with full marks, so the rule has to hold without those too
  lossy=$(awk -F'\t' '$3 != "exact"' "$root/r_$n.tsv")
  [ "$lossy" != "$(cat "$root/r_$n.tsv")" ] || continue
  [ "$size" != 1 ] || { echo "a store without a size was read as exact, its verdict does not count"; exit 1; }
  printf '\nN%s on the lossy files alone\n' "$r"
  echo "$lossy" > "$root/r.part"
  awk -F'\t' 'NR == FNR { keep[$1]; next } $1 in keep' "$root/r.part" "$root/m_$n.tsv" > "$root/m.part"
  "$PY" "$here/gate3b.py" "$root/m.part" "$root/r.part" "$size"
done
