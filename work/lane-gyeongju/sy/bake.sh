#!/bin/zsh
# bake.sh : generator, bake, pack
. ~/.cache/msa-diorama/lane-gyeongju.sh; export PYTHONPATH=.
python $S/sy/sy.py && DIORAMA_FORCE=1 python place.py tour-2815446 2>&1 | grep -v "near way" | tail -8 && $T/pack.sh tour-2815446 | tail -2
