#!/bin/zsh
# runf.sh <site> <folder> <jobs file>: one bake with its pictures, cameras may be given from the zero of the site with their field of view
. ~/.cache/msa-diorama/lane-jeju.sh; rm -f $S/$2.done; { FORCE=${FORCE-1}; DIORAMA_FORCE=$FORCE python place.py $1 > $S/bake.log 2>&1 && { grep -v "near way" $S/bake.log | tail -4 | cut -c1-300; $T/pack.sh $1; $T/shoot-free.sh $S/$2 $1 home=home ${(f)"$(<$3)"}; } || tail -5 $S/bake.log | cut -c1-900; } > $S/$2.log 2>&1; date +%T >> $S/$2.log; touch $S/$2.done
