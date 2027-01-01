#!/bin/bash
# wait for the running queue, then bake Lotte World again
S=~/.cache/msa-diorama/lane-main
until [ "$(grep -c 'Tests ' $S/bake3.log)" -ge 3 ]; do sleep 5; done
export DIORAMA_FORCE=1
bash $S/bake-one.sh tour-126498 lw > $S/bake4.log 2>&1
echo DONE >> $S/bake4.log
cat $S/bake3.log $S/bake4.log | cut -c1-220
