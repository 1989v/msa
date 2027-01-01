#!/bin/zsh
# ph2.sh <out>: two photographs from the shore beside the same views
. ~/.cache/msa-diorama/lane-gyeongju.sh; o=$S/ga/$1; mkdir -p $o
W=1440 H=1080 FOV=41.35 $T/shoot-free.sh $o tour-126078 p07=-63.4,617.2,4.7,-256.6,-261.2,38.1 | grep -v nodes
W=1500 H=1125 FOV=37.94 $T/shoot-free.sh $o tour-126078 p00=-463.2,693.2,6.3,101,-7.4,-24.2 | grep -v nodes
python -I $S/ga/tile.py $o/ph2.jpg 2 960 $S/ga/d/07.jpg $o/p07.jpg $S/ga/d/00.jpg $o/p00.jpg
