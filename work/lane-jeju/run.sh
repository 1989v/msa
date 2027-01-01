#!/bin/zsh
# run.sh <site> <folder> <jobs file>: one bake with its pictures, in the background
. ~/.cache/msa-diorama/lane-jeju.sh; rm -f $S/$2.done; FORCE=1 $T/cycle.sh $1 $S/$2 home=home ${(f)"$(<$3)"} > $S/$2.log 2>&1; date +%T >> $S/$2.log; touch $S/$2.done
