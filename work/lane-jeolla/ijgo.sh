#!/bin/bash
# ijgo.sh <out folder> name=ex,ey,ez,tx,ty,tz... : write the region, bake, pack, photograph, one sheet
. ~/.cache/msa-diorama/lane-jeolla.sh; export T; o=$1; shift
python $S/ij.py && FORCE=${FORCE-1} DIORAMA_FORCE=${FORCE-1} python place.py tour-127548 > $S/bake.log 2>&1 || { tail -5 $S/bake.log | cut -c1-600; exit 1; }
tail -2 $S/bake.log | cut -c1-300; $T/pack.sh tour-127548 2>&1 | tail -2 | cut -c1-200; FOV=${FOV:-50} W=${W:-1600} H=${H:-900} $T/shoot-free.sh $S/$o tour-127548 "$@" 2>&1 | tail -2
f=(); for j in "$@"; do f+=("$S/$o/${j%%=*}.jpg"); done; python $T/sheet.py ${COLS:-2} $S/$o/s.jpg "${f[@]}"
