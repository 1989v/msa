#!/bin/zsh
# winter views: winter.sh <out>
. ~/.cache/msa-diorama/lane-jeolla.sh; o=$1; mkdir -p $o/w; q=()
for j in $(tr ' ' '\n' < $S/drivejobs.txt | grep '^avenue\|^table\|^dgate') $(tr ' ' '\n' < $S/pondjobs.txt | grep '^p1'); do q+=(${j%:2}:3); done
FOV=44.9 W=1280 H=720 $T/shoot-free.sh $o/w tour-127916 $q; python $T/sheet.py 2 $o/w.jpg $o/w/avenue.jpg $o/w/table.jpg $o/w/dgate.jpg $o/w/p1.jpg
