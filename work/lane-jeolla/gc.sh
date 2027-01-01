#!/bin/bash
# gc.sh <out folder> [bake=1] : lay out, bake, pack, photograph every view in cgshots.txt; stops at the first failure
. ~/.cache/msa-diorama/lane-jeolla.sh
PYTHONPATH=. python $S/cgc.py > $S/ct.log 2>&1 || { tail -4 $S/ct.log | cut -c1-300; echo STOP layout; exit 1; }
DIORAMA_FORCE=1 python place.py tour-129507 > $S/bake.log 2>&1 || { tail -4 $S/bake.log | cut -c1-400; echo STOP bake; exit 1; }
bash $T/pack.sh tour-129507 2>&1 | tail -1 || exit 1
bash $T/shoot-free.sh $S/$1 tour-129507 home=home $(cat $S/cgshots.txt) > $S/shoot.log 2>&1; tail -1 $S/shoot.log | cut -c1-200
python $S/mont.py $S/$1 s 3 900 home west falls mojeon gwang plaza; python $S/mont.py $S/$1 q 3 900 stones reach arch stair air bridge; echo DONE
