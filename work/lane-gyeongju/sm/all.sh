#!/bin/zsh
# all.sh <folder> : every view that stands beside a photograph, and the opening view
. ~/.cache/msa-diorama/lane-gyeongju.sh; o=$1
$S/sm/shot.sh $o top=-8,22,262,-8,26,0 p055=-58,-41,2,-112,-27,13 corner=-62,97,2.2,-46,80,5.2 long=-44,92,9.5,-4,95,1 canopy=92,-27.5,2.4,40,-32,4.4 gate2=134,24,5,113,38,5.5 stn=150,38,15,131,76,8 road=141,-26,8.5,117,42,4.5 side=-40,98.5,2.0,8,91,4.2
HOUR=14 $S/sm/shot.sh $o stage=46,-33,2.2,26,-22,5.5
HOUR=20 $S/sm/shot.sh $o gate=140,-29,2.2,112,-26.5,5.4 night=70,-27.3,2.2,30,-31.5,3.6
$T/shoot-free.sh $S/sm/$o tour-132532 home=home
echo "shots done"
