#!/bin/zsh
# shots.sh <pictures> [names...]: the views of the photographs, then one sheet of them
. ~/.cache/msa-diorama/lane-gyeongju.sh; o=$S/up/$1; shift; mkdir -p $o
typeset -A V; V=(
 deck '!105.9,-249.2,30.9,70,-130,18:2:15:78'      obs2 '!-753,282,24.5,-690,-120,-4:2:14:52'   drone '!-1010,385,120,-960,-170,4:0:12:58'
 gold '!-1037,-112,1.3,-1046,-94,2.9:1:10:66'        somok '!100,992,5.5,70,900,-3:2:11:62'        old '!-1037,-112,1.3,-1046,-94,2.9:1:10:66'
 top '!30,-60,1900,30,-20,0:0:12:62'           home '!250,-420,92,-190,140,0:1:11:46'        levee '!662,126,7.4,720,262,5.6:1:10:62'
 stone '!24,-219.5,2.2,19,-210,1.6:1:14:58'    hide '!-473,-456,2.9,-466,-446,2.4:3:11:62'    bank '!-420,180,3.2,-380,275,2:1:10:55'
 winter '!250,-420,92,-190,140,0:3:11:46'      wet '!-700,-60,1.6,-560,-10,1:1:10:60' )
n=("$@"); [ $#n = 0 ] && n=(deck obs2 drone gold somok old home top); J=(); for k in $n; do J+=("$k=$V[$k]"); done
$T/shoot-free.sh $o tour-126737 $J | grep -i "error"; cd $S/up; python -I sheet.py $1/s.jpg 2 ${n/#/$1/} 2>/dev/null || python -I sheet.py ${o}/s.jpg 2 $(for k in $n; do echo $o/$k.jpg; done); ls $o | tr '\n' ' '
