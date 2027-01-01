#!/bin/bash
# resettle.sh <sites…> : place the named sites again, pack them, then repack whatever still names a replaced hall
. ~/.cache/msa-diorama/env.sh; W=~/.cache/msa-diorama/tools/rel; S=~/.cache/msa-diorama/tools/rel
bash $W/place.sh 3 "$@" 2>&1 | grep -vE "^ok" ; bash -c ". ~/.cache/msa-diorama/lane-main.sh >/dev/null 2>&1; $HOME/.cache/msa-diorama/tools/pack.sh $*" 2>&1 | grep -E "KB|rror|FAIL"; bash $S/settle.sh 2>&1 | grep -E "round|settled|rror|FAIL"
