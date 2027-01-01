import cv2,os,numpy as np; from fitna import *
x=np.load(S+'/fitna.npz')['x']; T,C,h,s,zh,zb=res(x,True); X='/private/tmp/claude-501/s/530539955265/scratchpad/'; R=S+'/ref/na/'
F={'a':'w4/03.jpg','b':'w4/27.jpg','c':'w3/04.jpg','d':'w5/03.jpg'}; o=[]
for v in K:
    k=2; im=cv2.resize(cv2.imread(R+F[v]),None,fx=k,fy=k); d=V[v]; c=C[v]
    for w in W:
        for P,col in((T[w][0],(0,255,255)),(T[w][1],(0,255,0))): q=proj(c,P,d['wh'])*k; cv2.polylines(im,[q.astype(int)],False,col,1)
        for p in d['rim'].get(w,[]): cv2.circle(im,tuple((p*k).astype(int)),3,(0,0,255),-1)
    t=np.linspace(0,2*np.pi,40); q=proj(c,np.c_[HUB-s*zh+np.c_[np.cos(t),np.sin(t)]*6,0*t+zh],d['wh'])*k; cv2.polylines(im,[q.astype(int)],False,(255,255,0),1); o.append(im)
cv2.imwrite(X+'f1.jpg',np.vstack([o[0][900:1660,450:1750],o[1][800:1660,880:2180]])); a=o[2][300:900]; b=o[3][:800]; b=np.pad(b,((0,0),(0,a.shape[1]-b.shape[1]),(0,0))); cv2.imwrite(X+'f2.jpg',np.vstack([a,b]))
