. ~/.cache/msa-diorama/lane-jeju.sh
python $S/gen_tj.py | grep -v "^[a-z-]* [0-9]*$"; python $S/match_tj.py $S/tj-m1.jpg $(cat $S/tj_ids) B4,B7 >/dev/null && python $S/match_tj.py $S/tj-m2.jpg $(cat $S/tj_ids) e,C5 > /dev/null
