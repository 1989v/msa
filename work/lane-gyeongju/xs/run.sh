#!/bin/zsh
# run.sh <out> jobs... : region file, bake, pictures; waits until it is done
. ~/.cache/msa-diorama/lane-gyeongju.sh; export PYTHONPATH=.; o=$S/xs/$1; shift; mkdir -p $o; rm -f $o/log.txt
python $S/xs/xs.py || exit 1
FORCE=1 $T/cycle.sh tour-2668973 $o "$@" > $o/log.txt 2>&1; tail -${TAIL-14} $o/log.txt
