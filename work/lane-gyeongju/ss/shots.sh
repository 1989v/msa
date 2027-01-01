#!/bin/zsh
# shots.sh <out> [only]: pictures from the solved places of the photographs, each with the field of view of its photograph
. ~/.cache/msa-diorama/lane-gyeongju.sh; o=$S/ss/$1; mkdir -p $o
while read -r w h f job; do n=${job%%=*}; [[ -n $2 && " ${@[2,-1]} " != *" $n "* ]] && continue; W=$w H=$h FOV=$f $T/shoot-free.sh $o tour-1115613 $job </dev/null 2>&1 | grep -i "shader\|error"; done <<J
1500 729 38.9 fjet=-15,96,3.0,12,-0.3,14.8
1500 844 39.7 stage=-153.85,-46.78,36.06,-163.37,-144.62,17.74:2:10
1500 843 45 walkN=360.5,-149,2.9,375,-118,1.6
1500 900 42 hotel=345,-156,3.0,282,-210,9:2:10
1500 900 50 south=598.2,-36.3,117.9,310.3,-37.8,33.7
1500 900 40 houses=-176,-128,11,-182,-172,13
