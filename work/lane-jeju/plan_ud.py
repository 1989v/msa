import json,sys,os,numpy as np,cv2
sys.path.insert(0,'.'); import sights
L=[json.loads(l.strip().rstrip(',')) for l in open('landmarks.json') if '"udo-cliff"' in l][0]
a=L['args']; S,_,_=sights.bluff(**a); o=S.over; V=S.m['b'].v[0]; n=o['n']; R=len(V)//n; Q=V.reshape(R,n,3); k=a['rows']
x0,y0,x1,y1=-300,-560,340,60; s=2.6; im=np.full((int((y1-y0)*s),int((x1-x0)*s),3),255,np.uint8); P=lambda p:np.round(np.c_[(p[:,0]-x0)*s,(y1-p[:,1])*s]).astype(np.int32)
for i,c in((2,(200,60,0)),(k+1,(0,0,220)),(R-3,(0,150,0))): cv2.polylines(im,[P(Q[i])],False,c,2)
for j in range(0,n,6): cv2.polylines(im,[P(Q[[k+1,R-3],j])],False,(180,220,180),1)
for g in range(-300,341,40): cv2.putText(im,str(g),(int((g-x0)*s),12),0,.4,(0,0,0)); 
for g in range(-560,61,40): cv2.putText(im,str(g),(0,int((y1-g)*s)),0,.4,(0,0,0))
cv2.imwrite(os.path.expanduser('~/.cache/msa-diorama/lane-jeju/plan_ud.png'),im); print(R,n)
