#!/bin/zsh
# ph.sh <out>: renderings from the solved positions of the photographs
. ~/.cache/msa-diorama/lane-gyeongju.sh; o=$S/xs/$1; J=("${(@f)$(PYTHONPATH=. python $S/xs/ph.py)}")
W=1024 H=592 FOV=46.54 $T/shoot-free.sh $o tour-2668973 $J[1]
W=2832 H=2124 FOV=48.6 $T/shoot-free.sh $o tour-2668973 $J[2]
