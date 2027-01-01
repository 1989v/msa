#!/bin/zsh
# run.sh <fn> <site> <dir> <cols> views... : write region, bake, shoot, sheet
. ~/.cache/msa-diorama/lane-chungcheong.sh
fn=$1; site=$2; dir=$3; cols=$4; shift 4
rm -f $S/$dir/sheet.jpg; python $S/chung.py $fn || exit 1
FORCE=1 $T/cycle.sh $site $S/$dir "$@" 2>&1 | tail -7; [ ${pipestatus[1]} = 0 ] || { echo BAKE FAILED; exit 1; }
cd $S/$dir; rm -f sheet.jpg; f=(); for v in "$@"; do f+=(${v%%=*}.jpg); done; python $T/sheet.py $cols sheet.jpg $f
