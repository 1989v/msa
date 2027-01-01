#!/bin/bash
# pack.sh site... : pack baked sites into this lane's checkout
set -eo pipefail; cd $LANE_ROOT/portal-fe/scripts/diorama; for i in "$@"; do python pack.py $i | tail -1; done; node pack.mjs $DIORAMA_WORK ../../public/dioramas/packs ../../src/pages/place/tour3d/diorama/packs.json "$@" | tail -2
n=$(basename $S); [ "$n" = lane-main ] || ( bash $T/save.sh ${n#lane-} 10 >> $S/save.log 2>&1 < /dev/null & )   # every pack also puts the sources on GitHub, at most once in ten minutes
