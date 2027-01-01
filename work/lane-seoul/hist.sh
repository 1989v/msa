# hist.sh <picture folder> [jobs to leave out]: bake, pack and photograph the history museum from the solved views, then the two sheets
. ~/.cache/msa-diorama/lane-seoul.sh; O=/private/tmp/claude-501/s/530539955265/scratchpad; D=$S/$1
DIORAMA_FORCE=1 python place.py tour-130361 > $S/bake.log 2>&1; tail -1 $S/bake.log | cut -c1-200; $T/pack.sh tour-130361; export ANCHOR=-20,62
MAXW=${MAXW:-20} W=1500 H=1000 $S/pshoot.sh $D tour-130361 "plaza=67.529,52.347,-0.891,48.129,53.461,3.844:1:12.5:65.17" "air=109.9,59.62,21.74,90.15,56.50,22.07:1:13:66" home=home "bridge=91,46.2,-1.0,79,53.6,-2.3:1:12.5" "tram=14.5,-4.5,.95,24,1.4,.75:1:12.5" "top=60,20,40,60,52,0:1:12.5" 2>&1 | grep -v " ok 0" | tail -4
MAXW=${MAXW:-20} W=1500 H=844 $S/pshoot.sh $D tour-130361 "lawn=85.000,38.096,-0.418,65.367,41.592,1.104:1:12.5:32.32" | grep -v " ok 0"
python $S/pairs.py $O/q.jpg 560 $D/plaza.jpg=$S/ref/sh/n2.jpg $D/air.jpg=$S/ref/sh/j2.jpg $D/lawn.jpg=$S/ref/sh/g2.jpg; python $S/pairs.py $O/q2.jpg 560 $D/bridge.jpg=$S/ref/sh/mh/m21.jpg $D/tram.jpg=$S/ref/sh/mh/m5.jpg $D/home.jpg=$D/top.jpg; date
