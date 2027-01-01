#!/bin/zsh
# run.sh <out> jobs... : region file, bake, pictures; waits until it is done
. ~/.cache/msa-diorama/lane-gyeongju.sh; export PYTHONPATH=.; o=$S/ss/$1; shift; mkdir -p $o; rm -f $o/log.txt
python $S/ss/blk.py && python $S/ss/ss.py || exit 1
FORCE=1 $T/cycle.sh tour-1115613 $o "$@" > $o/log.txt 2>&1; tail -${TAIL-14} $o/log.txt
