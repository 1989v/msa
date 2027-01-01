#!/bin/zsh
# go.sh <bake> <pictures>: generate, bake and photograph, then put the pictures on one sheet
. ~/.cache/msa-diorama/lane-gyeongju.sh; PYTHONPATH=$PWD:$S:$S/jw python $S/jw/jw.py | tail -3; $S/jw/run.sh $1 home > $S/jw/$1.out 2>&1; tail -2 $S/jw/$1.out; grep -q "KB" $S/jw/$1.out || exit 1
cd $S/jw; ./shots.sh $2 012 023 002 006 061 017 007 064 | grep -i error; $T/shoot-free.sh $S/jw/$2 tour-126020 'top=!30,-30,230,31,-20,0:2:12:50' | grep -i error
python -I - $2 <<'P'
import cv2,sys,numpy as np
d=sys.argv[1]; L=lambda n:cv2.imread(f'{d}/{n}'); q=lambda i,w=800:cv2.resize(i,(w,int(w*i.shape[0]/i.shape[1])),interpolation=cv2.INTER_AREA)
a=[q(L(n)) for n in('v061.jpg','v007.jpg','v012.jpg','v006.jpg','v017.jpg','v002.jpg')]; h=min(x.shape[0] for x in a); a=[x[:h] for x in a]; cv2.imwrite(f'{d}/all.jpg',np.vstack([np.hstack(a[i:i+2]) for i in(0,2,4)]+[q(L('top.jpg'),1600)]))
P
