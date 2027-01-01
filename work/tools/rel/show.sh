#!/bin/bash
# show.sh <out folder> <sheet.jpg> <columns> <sites…> : pack the placed sites, photograph their first view, and lay them on one sheet
. ~/.cache/msa-diorama/lane-main.sh >/dev/null 2>&1; W=~/.cache/msa-diorama/tools/rel; o=$1; s=$2; c=$3; shift 3
[ -n "$NOPACK" ] || $T/pack.sh "$@" 2>&1 | tail -3; mkdir -p $W/$o; f=()
for i in "$@"; do $T/shoot.sh $W/$o $i $i=home > $W/log/shot-$i.log 2>&1; grep -E "ERR|EXC|did not" $W/log/shot-$i.log; f+=("$W/$o/$i.jpg"); done
python $T/sheet.py $c $W/$s "${f[@]}"
