#!/bin/zsh
# big.sh out.jpg cols width files... : plain sheet at a chosen cell width
python - "$@" <<'P'
import cv2,sys,numpy as np
o,c,w,*F=sys.argv[1:]; c=int(c); w=int(w); R=[]
for f in F:
    a=cv2.imread(f); a=cv2.resize(a,(w,int(a.shape[0]*w/a.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(a,f.split('/')[-1].split('.')[0],(6,22),0,.7,(0,0,255),2); R.append(a)
h=max(a.shape[0] for a in R); R=[cv2.copyMakeBorder(a,0,h-a.shape[0],0,4,0) for a in R]
while len(R)%c: R.append(np.zeros_like(R[0]))
cv2.imwrite(o,np.vstack([np.hstack(R[i:i+c]) for i in range(0,len(R),c)]),[1,88])
P
