# contact sheet of the pictures in <folder>/w : web.py <folder> [min side]
import cv2,glob,sys,numpy as np
S=sys.argv[1].rstrip('/')+'/'; m=int(sys.argv[2]) if len(sys.argv)>2 else 300; R=[]; seen=set()
for f in sorted(glob.glob(S+'w/*.img')):
    a=cv2.imread(f)
    if a is None or min(a.shape[:2])<m: continue
    h=cv2.resize(cv2.cvtColor(a,6),(8,8),interpolation=3); h=bytes((h>h.mean()).astype(np.uint8).ravel())
    if h in seen: continue
    seen.add(h); k=min(480/a.shape[1],330/a.shape[0]); b=cv2.resize(a,None,fx=k,fy=k,interpolation=3); c=np.zeros((336,486,3),np.uint8); c[:b.shape[0],:b.shape[1]]=b; cv2.putText(c,f.split('/')[-1][:-4]+f' {a.shape[1]}',(8,30),0,.9,(0,0,255),2); R.append(c)
print(len(R))
for p in range(0,len(R),40):
    Q=R[p:p+40]
    while len(Q)%5: Q.append(np.zeros((336,486,3),np.uint8))
    cv2.imwrite(S+f'web{p//40}.jpg',np.vstack([np.hstack(Q[i:i+5]) for i in range(0,len(Q),5)]),[1,82])
