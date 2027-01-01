#!/bin/bash
# place.sh <parallel> <sites…> : place sites again with the merged generators, keeping the building models
. ~/.cache/msa-diorama/env.sh; export OMP_NUM_THREADS=2 DIORAMA_FORCE=; n=$1; shift; printf '%s\n' "$@" | xargs -P $n -n 1 ~/.cache/msa-diorama/tools/rel/one.sh
