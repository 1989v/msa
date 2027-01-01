#!/bin/zsh
# shots.sh <out> [photo numbers... | rock | yard]: pictures from the solved photo cameras, in the season of the photo (heights from the zero of the site)
. ~/.cache/msa-diorama/lane-gyeongju.sh; o=$S/jw/$1; shift; mkdir -p $o; J=()
for a in "$@"; do case $a in
 rock) J+=("nw=!60,620,190,275,350,165:2:16:40" "near=!190,235,150,258,305,172:2:12:45" "east=!430,180,230,285,310,175:2:10:40");;
 yard) J+=("yard=!20,-70,22,45,-10,4:2:12:50");;
 002|012|017|030|014) J+=($(python $S/jw/jobs.py ${SUN:-1:11} $a));;
 *) J+=($(python $S/jw/jobs.py ${SUN:-2:11} $a));; esac; done
W=1280 H=843 $T/shoot-free.sh $o tour-126020 $J > $o/shots.txt 2>&1; grep -i "error" $o/shots.txt; ls $o
