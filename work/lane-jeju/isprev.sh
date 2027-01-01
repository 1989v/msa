#!/bin/zsh
# isprev.sh <near 0|1> <out name> cams...   all the Insadong items in the quick preview
. ~/.cache/msa-diorama/lane-jeju.sh; n=$1; o=$2; shift 2
NEAR=$n SID=tour-264353 python $S/prev.py $S/$o.jpg $(python -c "
import json;print(','.join(l['id'] for l in json.load(open('landmarks.json')) if l['id'].startswith('is-')))") "$@" > $S/$o.txt 2>&1; cut -c1-110 $S/$o.txt | tail -${TAIL:-45}
