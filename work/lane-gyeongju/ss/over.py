"""draw the blocks at the height of their roofs over the aerial photograph: python over.py x0 x1 y0 y1 scale [foot]"""
import os,sys,cv2,numpy as np,json; S=os.environ['S']+'/ss/'; sys.path.insert(0,S); from cam import proj,back
C=np.load(S+'cam3.npy'); x0,x1,y0,y1,K=map(int,sys.argv[1:6]); a=cv2.imread(S+'p/25.jpg'); b=cv2.resize(a[y0:y1,x0:x1],None,fx=K,fy=K,interpolation=cv2.INTER_LANCZOS4); c=b.copy()
R=json.load(open(os.environ['LANE_ROOT']+'/portal-fe/scripts/diorama/regions/suseong.json')); pins=np.array(R['pins'],float); g=lambda p:float(pins[np.hypot(*(pins[:,:2]-p).T).argmin(),2])
for q in json.load(open(S+'blocks.json')):
    p=np.array(q['q'],float); z0=min(g(v) for v in p); z=z0+q.get('up',0)+q['n']*q['fh']
    for zz,col in((z0,(0,200,255)),(z,(0,0,255))): u=(proj(C,np.c_[p,np.full(len(p),zz)])-[x0,y0])*K; cv2.polylines(c,[u.astype(int)],True,col,1)
    cv2.putText(c,q['id'],tuple(u[0].astype(int)),0,.5,(0,0,255),1)
for k in range(x0-x0%10+10,x1,10): cv2.putText(b,str(k),((k-x0)*K,12),0,.4,(0,255,255),1); cv2.line(b,((k-x0)*K,0),((k-x0)*K,b.shape[0]),(0,255,255),1) if k%20==0 else None
for k in range(y0-y0%10+10,y1,10): cv2.putText(b,str(k),(0,(k-y0)*K),0,.4,(0,255,255),1); cv2.line(b,(0,(k-y0)*K),(b.shape[1],(k-y0)*K),(0,255,255),1) if k%20==0 else None
cv2.imwrite(S+'now9.jpg',np.hstack([b,c]))
