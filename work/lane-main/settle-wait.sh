#!/bin/bash
# waits for the running repack, then repacks whatever still names a replaced hall
while kill -0 12480 2>/dev/null; do sleep 5; done
. ~/.cache/msa-diorama/lane-main.sh; bash $T/rel/settle.sh > $S/settle-0101b.log 2>&1; tail -3 $S/settle-0101b.log
