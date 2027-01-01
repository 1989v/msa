#!/bin/zsh
# pv.sh cell: draws the rock without a bake beside the photo
. ~/.cache/msa-diorama/lane-gyeongju.sh; export PYTHONPATH=$PWD:$S
python $S/jw/prev.py $S/jw/p.jpg ${1-1.1} 002 -210,825,120,265,370,165,1900 420,120,190,280,320,160,1100 || exit 1
python - <<'P'
import cv2,os,numpy as np
S=os.environ['S']+'/jw/'; a=cv2.imread(S+'w/002.img')[110:480,300:900]; b=cv2.imread(S+'p0.jpg')[110:480,300:900]; cv2.imwrite(S+'pv.jpg',np.hstack([cv2.resize(x,None,fx=1.7,fy=1.7,interpolation=cv2.INTER_AREA) for x in(a,b)]))
P
