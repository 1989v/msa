#!/bin/zsh
# bake.sh : generator, bake, pack
. ~/.cache/msa-diorama/lane-gyeongju.sh; export PYTHONPATH=.
python $S/sm/sm.py && DIORAMA_FORCE=1 python place.py tour-132532 2>&1 | grep -v "near way" | tail -8 && $T/pack.sh tour-132532 | tail -2
