#!/bin/zsh
# shot.sh <out> name=ex,ey,ez,tx,ty,tz ... : free camera pictures, heights from the ground under the target
. ~/.cache/msa-diorama/lane-gyeongju.sh; o=$S/sm/$1; shift; mkdir -p $o; J=(); for j in "$@"; do J+=("$j:1:${HOUR-15}"); done
$S/sy/free.sh $o tour-132532 "${J[@]}" | tail -${#J}
