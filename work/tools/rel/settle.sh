#!/bin/bash
# settle.sh : repack every site that names a hall file which has since been replaced
S=~/.cache/msa-diorama/tools/rel; . ~/.cache/msa-diorama/env.sh
for round in 1 2 3; do
  ids=$(cd ../.. && node $S/missing.mjs | grep -oE "'tour-[0-9]+'|gyeongbokgung" | tr -d "'" | sort -u | tr "\n" " "); [ -z "${ids// /}" ] && { echo "settled after $((round-1)) rounds"; exit 0; }
  echo "round $round:" $ids; for i in $ids; do [ -f $DIORAMA_WORK/$i/site.pkl ] || DIORAMA_FORCE= python place.py $i > $S/re-$i.log 2>&1 || echo "FAILED $i"; done; bash -c ". $HOME/.cache/msa-diorama/lane-main.sh; $HOME/.cache/msa-diorama/tools/pack.sh $ids"
done; echo "NOT settled"; exit 1
