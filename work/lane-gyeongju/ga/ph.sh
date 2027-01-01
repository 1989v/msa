#!/bin/zsh
# ph.sh <out>: the frames of the photographs, side by side with them
. ~/.cache/msa-diorama/lane-gyeongju.sh; o=$S/ga/$1; mkdir -p $o
W=1500 H=844 FOV=41.52 $T/shoot-free.sh $o tour-126078 p03=1180.4,231.1,212.5,377.1,-141.2,51.0 | grep -v nodes
W=1500 H=962 FOV=12.71 $T/shoot-free.sh $o tour-126078 p04=1611.4,704.4,10.4,641.7,-0.9,57.7:1:8.5 | grep -v nodes
W=1500 H=624 FOV=12.88 $T/shoot-free.sh $o tour-126078 p10=2246.2,402.0,4.4,1111.7,12.9,41.1 | grep -v nodes
python -I $S/ga/tile.py $o/ph.jpg 2 960 $S/ga/c/03.jpg $o/p03.jpg $S/ga/c/04.jpg $o/p04.jpg $S/ga/c/10.jpg $o/p10.jpg
