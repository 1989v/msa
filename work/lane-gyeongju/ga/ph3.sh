#!/bin/zsh
# ph3.sh <out>: the row of buildings beside its photographs
. ~/.cache/msa-diorama/lane-gyeongju.sh; o=$S/ga/$1; mkdir -p $o
W=1800 H=510 FOV=7.32 $T/shoot-free.sh $o tour-126078 pk1=-700,330,4.5,81.1,774.9,48.3 | grep -v nodes
W=1200 H=1238 FOV=33.4 $T/shoot-free.sh $o tour-126078 pk4=-197,698,4.2,627.2,360,139.7 | grep -v nodes
W=1500 H=1125 FOV=38 $T/shoot-free.sh $o tour-126078 p12=-75,560,12,-760,290,40 | grep -v nodes
python -I $S/ga/tile.py $o/ph3.jpg 2 960 $S/ga/d/k1.jpg $o/pk1.jpg $S/ga/d/k4.jpg $o/pk4.jpg $S/ga/d/12.jpg $o/p12.jpg
