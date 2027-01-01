#!/bin/zsh
# shot.sh <folder> [names…] : photographs from the solved viewpoints
. ~/.cache/msa-diorama/lane-gyeongju.sh; o=$1; shift; J=(); for n in "$@"; do J+=("$(grep "^$n=" $S/lo/jobs.txt || echo "$n=home")"); done
perl -e 'alarm 560; exec @ARGV' bash $T/shoot-free.sh $S/lo/$o tour-126498 $J 2>&1 | grep -v "^{}" | tail -6
