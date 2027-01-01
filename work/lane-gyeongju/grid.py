"""numbered contact sheet: python grid.py out.jpg cols w files..."""
import cv2,sys,numpy as np
o,c,w,*F=sys.argv[1:]; c=int(c); w=int(w); h=int(w*.72); R=[]
for f in F:
    a=cv2.imread(f)
    if a is None: continue
    k=min(w/a.shape[1],h/a.shape[0]); b=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); d=np.zeros((h+4,w+4,3),np.uint8); d[:b.shape[0],:b.shape[1]]=b; cv2.putText(d,f.split('/')[-1].split('.')[0],(6,24),0,.8,(0,0,255),2); R.append(d)
while len(R)%c: R.append(np.zeros((h+4,w+4,3),np.uint8))
cv2.imwrite(o,np.vstack([np.hstack(R[i:i+c]) for i in range(0,len(R),c)]),[1,85])
