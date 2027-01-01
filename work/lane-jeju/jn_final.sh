#!/bin/zsh
. ~/.cache/msa-diorama/lane-jeju.sh; rm -f $S/jn_final.done
$S/runf.sh tour-128834 jn-26 $S/jn_jobs21.txt
for v in home=home road=129.7,-322,1.6,107,-270,3.4 top=230,-330,120,60,-120,0 yard=-89.2,229.4,1.7,-95.6,221.7,1.94; do bash $S/ratio.sh jn-26 "tour-128834|$v" 2>&1 | grep tour >> $S/jn-26.ratio; done; touch $S/jn_final.done
