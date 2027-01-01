#!/bin/zsh
# go.sh <bake> [jobs...]: region file and bake
. ~/.cache/msa-diorama/lane-gyeongju.sh; o=$S/up/$1; mkdir -p $o; PYTHONPATH=$PWD:$S:$S/up python $S/up/up.py | tail -2 || exit 1
FORCE=1 $T/cycle.sh tour-126737 $o home > $o/log.txt 2>&1; k=$?; tail -${TAIL-22} $o/log.txt; exit $k
