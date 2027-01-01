import cv2; from fitna2 import *
x=np.load(S+'/fitna2.npz')['x']; T,C,h,s,zh,zb,g=res2(x,True); X='/private/tmp/claude-501/s/530539955265/scratchpad/'; R=S+'/ref/na/'
F={'a':'w4/03.jpg','b':'w4/27.jpg','c':'w3/04.jpg','d':'w5/03.jpg'}; o=[]
for v in K:
    k=2; im=cv2.resize(cv2.imread(R+F[v]),None,fx=k,fy=k); d=V[v]; c=C[v]
    for w in W:
        for P,col in((T[w][0],(0,255,255)),(T[w][1],(0,255,0)),(T[w][2],(255,0,255))): cv2.polylines(im,[(proj(c,P,d['wh'])*k).astype(int)],False,col,1)
        if ROW[w][0]==v:
            t,ur,vr=g[w]; a=frame(w,t); n=np.array([-a[1],a[0]])
            for u in ur: Pq=HUB+u*a+np.linspace(-22,22,23)[:,None]*n; cv2.polylines(im,[(proj(c,np.c_[Pq,H2(w,h[w],Pq)],d['wh'])*k).astype(int)],False,(0,0,255),1)
            for u in vr: Pq=HUB+np.linspace(26,70,23)[:,None]*a+u*n; cv2.polylines(im,[(proj(c,np.c_[Pq,H2(w,h[w],Pq)],d['wh'])*k).astype(int)],False,(0,120,255),1)
    o.append(im)
cv2.imwrite(X+'f1.jpg',np.vstack([o[0][900:1660,450:1750],o[1][800:1660,880:2180]])); a=o[2][300:900]; b=o[3][:800]; b=np.pad(b,((0,0),(0,a.shape[1]-b.shape[1]),(0,0))); cv2.imwrite(X+'f2.jpg',np.vstack([a,b]))
