#!/bin/zsh
# shot.sh <out> name=eye,target ... : free camera pictures of what is packed now, at HOUR (15)
. ~/.cache/msa-diorama/lane-gyeongju.sh; export PYTHONPATH=.; o=$S/sy/$1; shift; mkdir -p $o; J=("${(@f)$(python $S/sy/jobs.py ${HOUR-15} "$@")}")
$S/sy/free.sh $o tour-2815446 "${J[@]}" | tail -${#J}
