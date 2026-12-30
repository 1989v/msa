#!/bin/zsh
# Bake every tour site (or the given ids), several at a time, then pack them.
# usage: bake-all.sh [site…]   needs DIORAMA_WORK DIORAMA_DEM DIORAMA_NODE DIORAMA_OSMX
cd ${0:a:h}; tours=../../public/dioramas/tours; ids=($@); (( $# )) || ids=(${${(f)"$(ls $tours/*.json)"}:t:r}); ids=(${ids:#(index|points)})
mkdir -p $DIORAMA_WORK/log; export OMP_NUM_THREADS=${DIORAMA_THREADS:-4} OPENBLAS_NUM_THREADS=${DIORAMA_THREADS:-4}
print -l $ids | xargs -P ${DIORAMA_JOBS:-4} -I{} zsh -c 'python place.py {} > $DIORAMA_WORK/log/{}.txt 2>&1 && echo "ok {}" || echo "FAILED {}"'
