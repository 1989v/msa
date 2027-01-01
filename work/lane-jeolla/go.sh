#!/bin/bash
# go.sh <out folder> : lay out, bake, pack, photograph every view in shots.txt; stops at the first failure
. ~/.cache/msa-diorama/lane-jeolla.sh
PYTHONPATH=. python $S/ct.py > $S/ct.log 2>&1 || { tail -4 $S/ct.log | cut -c1-300; echo STOP layout; exit 1; }
DIORAMA_FORCE=1 python place.py tour-264512 > $S/bake.log 2>&1 || { tail -4 $S/bake.log | cut -c1-300; echo STOP bake; exit 1; }
bash $T/pack.sh tour-264512 2>&1 | tail -1 || exit 1
bash $T/shoot-free.sh $S/$1 tour-264512 home=home $(PYTHONPATH=. python $S/cam.py 37.4737962 126.6191480 37.4757 126.6188 $(cat $S/shots.txt)) > $S/shoot.log 2>&1; tail -1 $S/shoot.log | cut -c1-200
python $S/mont.py $S/$1 s 3 900 home station back gate up mid gong plaza teahouse; python $S/mont.py $S/$1 q 3 900 down manda noodle culture gilded steps pic street corner; echo DONE
