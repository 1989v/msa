#!/bin/bash
# usage: bash bake-th.sh <out folder>   bakes Taehwa, packs it and photographs it from every camera in th_jobs.txt
. ~/.cache/msa-diorama/lane-jeju.sh
L=$S/$1-bake.log
if DIORAMA_FORCE=1 python place.py tour-128202 > $S/bake.log 2>&1; then grep "left out\|nodes\|lit" $S/bake.log > $L; $T/pack.sh tour-128202 >> $L 2>&1; bash $S/shoot-th.sh $1; else tail -5 $S/bake.log > $L; fi
date +%T >> $L
