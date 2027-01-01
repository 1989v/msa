#!/bin/bash
# hsgo.sh <out folder> name=ex,ey,ez,tx,ty,tz... : bake the fortress, pack, photograph, one sheet
. ~/.cache/msa-diorama/lane-jeolla.sh; o=$1; shift
[ -n "$KEEPZ" ] || { python $S/hs.py >/dev/null && PYTHONPATH=. python $S/hsprobe.py tour-125555 $S/hsrel.pkl > $S/probe.log 2>&1; tail -1 $S/probe.log | cut -c1-300; }
python $S/hs.py && FORCE=${FORCE-1} DIORAMA_FORCE=${FORCE-1} python place.py tour-125555 > $S/bake.log 2>&1 || { tail -5 $S/bake.log | cut -c1-600; exit 1; }
$T/pack.sh tour-125555 2>&1 | tail -2 | cut -c1-200; FOV=${FOV:-50} W=1600 H=900 $T/shoot-free.sh $S/$o tour-125555 "$@" 2>&1 | tail -2
f=(); for j in "$@"; do f+=("$S/$o/${j%%=*}.jpg"); done; python $T/sheet.py 2 $S/$o/s.jpg "${f[@]}"
