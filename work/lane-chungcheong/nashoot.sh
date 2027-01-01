#!/bin/bash
# nashoot.sh <out folder> cams… : photographs the model from the cameras of the photos
o=$1; shift; for c in "$@"; do l=$(python $S/nacam.py $c | tail -1); e=${l%%|*}; j=${l##*|}; env $e $T/shoot-free.sh $o tour-2675068 "$j" 2>&1 | tail -2; done
