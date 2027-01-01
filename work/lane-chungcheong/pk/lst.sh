. ~/.cache/msa-diorama/lane-chungcheong.sh
while IFS='|' read -r k n f v1 v2; do PYTHONPATH=. python $S/peek.py $S/pk/$k.jpg "$n" $f "$v1" "$v2" 2>&1 | tail -1; done
