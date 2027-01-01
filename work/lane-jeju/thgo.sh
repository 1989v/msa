#!/bin/bash
. ~/.cache/msa-diorama/lane-jeju.sh
python $S/gen_th.py > /dev/null 2>&1; git checkout HEAD -- landmarks.json
$S/run.sh tour-128202 $1 $S/th_jobs.txt > /dev/null 2>&1
