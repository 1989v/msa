#!/bin/bash
# cycle.sh <site> <out folder> jobs... : bake, pack, photograph; stops at the first failure
cd $LANE_ROOT/portal-fe/scripts/diorama; id=$1; o=$2; shift 2
DIORAMA_FORCE=${FORCE-1} python place.py $id > $S/bake.log 2>&1 || { tail -5 $S/bake.log | cut -c1-600; exit 1; }
grep -v "near way" $S/bake.log | tail -3 | cut -c1-300; $T/pack.sh $id || exit 1; $T/shoot.sh $o $id "$@"
