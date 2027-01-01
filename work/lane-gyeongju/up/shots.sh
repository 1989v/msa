#!/bin/zsh
# shots.sh <pictures> [names...]: the views of the photographs, then one sheet of them
. ~/.cache/msa-diorama/lane-gyeongju.sh; o=$S/up/$1; shift; mkdir -p $o
typeset -A V; V=(
 deck '!103.4,-252.6,31.9,88,-190,24:2:15:72'      obs2 '!-744,276,29.5,-690,-120,-4:2:14:52'   drone '!-1010,385,120,-960,-170,4:1:12:58'
 gold '!-560,360,14,-380,-60,-2:2:13:50'        somok '!100,992,5.5,70,900,-3:2:11:62'        old '!-1034,-127,1.3,-1053,-104,3.0:1:10:66'
 top '!30,-60,1900,30,-20,0:0:12:62'           home '!-1005,395,112,-925,-60,0:1:11:46'        levee '!662,126,7.4,720,262,5.6:1:10:62'
 rocks '!20,-226,3.2,20,-216,1.2:1:14:62' stone '!20,-222,2.3,20.5,-210,1.9:1:14:58'    hide '!-464,-463.5,3.0,-466,-448,2.9:3:11:58'    bank '!-420,180,3.2,-380,275,2:1:10:55'
 hall '!330,-716,27.2,338,-684,28.6:1:12:62' cross '!-1088,-60,3.2,-1070,-47,.4:1:11:62'
 winter '!196,-352,60,-70,60,0:3:11:46'      wet '!-700,-60,1.6,-560,-10,1:1:10:60' )
n=("$@"); [ $#n = 0 ] && n=(deck obs2 drone gold somok old home top); J=(); for k in $n; do J+=("$k=$V[$k]"); done
$T/shoot-free.sh $o tour-126737 $J | grep -i "error"; cd $S/up; python -I sheet.py $1/s.jpg 2 ${n/#/$1/} 2>/dev/null || python -I sheet.py ${o}/s.jpg 2 $(for k in $n; do echo $o/$k.jpg; done); ls $o | tr '\n' ' '
