#!/bin/bash
# bake + pack + photograph: wm.sh <outdir> [b] jobs…   (b: skip the bake)
. ~/.cache/msa-diorama/lane-seoul.sh; OUT=$1; shift
if [ "$1" = b ]; then shift; else python -c "import landmarks,runpy; runpy.run_path('landmarks.py',run_name='__main__')" > $S/lm.log 2>&1 || { tail -4 $S/lm.log; exit 1; }; DIORAMA_FORCE=1 python place.py tour-2492348 > $S/bake.log 2>&1 || { tail -6 $S/bake.log | cut -c1-500; exit 1; }; tail -1 $S/bake.log | cut -c1-200; $T/pack.sh tour-2492348 | grep -o 'tour-2492348 base.*'; fi
Q=(); for a in "$@"; do case $a in @*) Q+=("$(cd $S; python nst_jobs.py ${a#@} | sed 's/^[0-9]* //')");; *) Q+=("$a");; esac; done; set -- "${Q[@]}"
rm -f $OUT/*.jpg
[ $# -gt 0 ] && ANCHOR=${ANCHOR:-0,0} W=${W:-1500} H=${H:-1125} MAXW=${MAXW:-20} $S/pshoot.sh $OUT tour-2492348 "$@" | grep -v "^ok\| ok [1-9]" | tail -8
