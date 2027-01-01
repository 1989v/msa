#!/bin/zsh
# cyc.sh <out>: generate, bake and take the standard pictures in the frames of the photographs
. ~/.cache/msa-diorama/lane-gyeongju.sh; export PYTHONPATH=.; o=$1; $S/gw/run.sh $o home=home | tail -4; grep -q "base .* KB" $S/gw/$o/log.txt || { tail -5 $S/bake.log; exit 1; }; grep -i "error\|Traceback" $S/gw/$o/log.txt | head
W=1126 H=1500 FOV=46.2 $T/shoot.sh $S/gw/$o tour-2723688 $(python $S/gw/cam.py | grep ^p088) | grep -v nodes
W=1500 H=999 FOV=46 $T/shoot.sh $S/gw/$o tour-2723688 $(python $S/gw/cam.py | grep ^p002) | grep -v nodes
W=1500 H=999 FOV=52 $T/shoot.sh $S/gw/$o tour-2723688 $(python $S/gw/cam.py | grep -v "^p0") | grep -v nodes
$T/shoot.sh $S/gw/$o tour-2723688 road=30,-10,45,34,-32,0:2 winter=-44,66,42,3,-48,0:3 spring=-44,66,42,3,-48,0:0 night=-20,-2,18,6,-40,1:1:20 wood=52,-122,6,95,-190,2:2 shel=-62,-8,12,-91,-30,3:2 | grep -v nodes
python $T/sheet.py 2 $S/gw/$o/s3.jpg $S/gw/$o/{road,winter,wood,shel}.jpg
python $T/sheet.py 2 $S/gw/$o/s1.jpg $S/gw/v1.jpg $S/gw/$o/p088.jpg $S/gw/v3.jpg $S/gw/$o/p002.jpg; python $T/sheet.py 2 $S/gw/$o/s2.jpg $S/gw/$o/{home,rest,cairn,low,deck,path}.jpg
