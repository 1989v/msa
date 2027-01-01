"""contact sheet of look-only pictures: sheet.py out.jpg cols files..."""
import cv2,sys,numpy as np
o,n,*F=sys.argv[1:]; n=int(n); W=1800//n; T=[]
for f in F:
    i=cv2.imdecode(np.fromfile(f,np.uint8),1)
    if i is None: continue
    h=int(W*.68); s=min(W/i.shape[1],h/i.shape[0]); j=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); c=np.zeros((h,W,3),np.uint8); c[:j.shape[0],:j.shape[1]]=j; cv2.putText(c,f.split('/')[-1].split('.')[0],(6,h-8),0,.8,(0,255,255),2); T.append(c)
while len(T)%n: T.append(np.zeros_like(T[0]))
cv2.imwrite(o,np.vstack([np.hstack(T[i:i+n]) for i in range(0,len(T),n)]))
