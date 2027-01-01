#!/bin/zsh
# views.sh <out> : the site photographs from their own cameras, and the sheets
. ~/.cache/msa-diorama/lane-gyeongju.sh; o=$S/gg/$1; mkdir -p $o
python $S/gg/views.py jobs | while read h f j; do W=1400 H=$h FOV=$f $T/shoot.sh $o tour-128022 $j < /dev/null | grep -v nodes; done; python $S/gg/views.py sheet $1
