# 꽃지를 만들고 굽고, 사진을 푼 카메라로 찍는다
set -e; . ~/.cache/msa-diorama/lane-chungcheong.sh; export PYTHONPATH=.:$PYTHONPATH:$S; python $S/chung.py kkotji && python $S/tight.py sites/tour-126695.json && FORCE=1 $T/cycle.sh tour-126695 $S/q/$1 v=home 2>&1 | tail -5 && bash $S/kjdusk.sh $1 && bash $S/kjs.sh $1; python3 $S/kjc.py $1
