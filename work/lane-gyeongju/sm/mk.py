import sys,cv2,os,numpy as np
d,out=sys.argv[1:3]; skip=set(sys.argv[3].split(',')) if len(sys.argv)>3 else set(); C=[]
for f in sorted(os.listdir(d)):
    if f[:-4] in skip: continue
    a=cv2.imread(f'{d}/{f}')
    if a is None or min(a.shape[:2])<120: continue
    k=min(620/a.shape[1],430/a.shape[0]); b=np.zeros((430,620,3),np.uint8); t=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)[:430,:620]; b[:t.shape[0],:t.shape[1]]=t; cv2.putText(b,f[:-4],(6,24),0,.8,(0,0,255),2); C.append(b)
while len(C)%3: C.append(np.zeros((430,620,3),np.uint8))
cv2.imwrite(out,np.vstack([np.hstack(C[i:i+3]) for i in range(0,len(C),3)]),[1,88]); print(len(C))
