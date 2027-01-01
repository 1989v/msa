#!/bin/zsh
# ab.sh <out> : the two photographs of the lighthouse head from their own cameras, and the sheets
. ~/.cache/msa-diorama/lane-gyeongju.sh; o=$S/gg/$1; mkdir -p $o; J=($(python $S/gg/cams.py '(0.,-4.)' -107))
W=1600 H=1600 FOV=47 $T/shoot.sh $o tour-128022 $J[1]:1:${HA-15} | grep -v nodes; W=1600 H=1454 FOV=41.5 $T/shoot.sh $o tour-128022 $J[2]:1:${HB-10} | grep -v nodes; python $S/gg/cmp.py $1
