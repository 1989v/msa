import cv2,glob,numpy as np,sys
R=[]
for f in sorted(glob.glob(sys.argv[1]+'/*.img')):
    a=cv2.imread(f)
    if a is None: print('bad',f); continue
    k=min(390/a.shape[1],290/a.shape[0]); b=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); c=np.zeros((296,396,3),np.uint8); c[:b.shape[0],:b.shape[1]]=b; cv2.putText(c,f.split('/')[-1][:-4],(8,36),0,1.1,(0,0,255),3); R.append(c)
while len(R)%5: R.append(np.zeros((296,396,3),np.uint8))
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(R[i:i+5]) for i in range(0,len(R),5)]))
