#!/bin/zsh
# all.sh <folder> : every view that stands beside a photograph, and the opening view
. ~/.cache/msa-diorama/lane-gyeongju.sh; o=$1
$S/sm/shot.sh $o top=-8,22,262,-8,26,0 p055=-58,-41,2,-112,-27,13 corner=-59.5,95.5,2.0,-46,82,4.6 long=21.5,93.7,6.7,-20,90.8,1.2 canopy=92,-27.5,2.4,40,-32,4.4 gate2=134,24,5,113,38,5.5 stn=139,7,8.2,131.5,60,9.5 road=142.5,9.5,9.0,125,52,7.4 side=-53.5,72,1.8,-49,30,4.2
HOUR=14 $S/sm/shot.sh $o stage=12,-34.5,2.0,52,-26,6.5
HOUR=20 $S/sm/shot.sh $o gate=140,-29,2.2,112,-26.5,5.4 night=70,-27.3,2.2,30,-31.5,3.6
$T/shoot-free.sh $S/sm/$o tour-132532 home=home
echo "shots done"
