"""python seena.py out.jpg [noglass] a|b|c|d … : the glasshouse drawn flat-shaded from the cameras solved from the photographs"""
import sys,numpy as np,cv2,importlib; from castna import *; import quick, glasshouse as G
out=sys.argv[1]; ng='noglass' in sys.argv; near='near' in sys.argv; vs=[a for a in sys.argv[2:] if a in 'abcd']; Sx=[G.iris_petal(k)[1 if near else 0] for k in('NE','NW','S')]+[G.iris_hall()[1 if near else 0]]; VV=[];CC=[];RR=[]
for s in Sx: 
    if ng: s.m.pop('clearglass',None)
    a=quick.tris(s); VV.append(a[0]);CC.append(a[1]);RR.append(a[2])
Vt=np.concatenate(VV)+[*O,0]; Ct=np.concatenate(CC); Rt=np.concatenate(RR); ims=[]; F={'a':'w4/03.jpg','b':'w4/27.jpg','c':'w3/04.jpg','d':'w5/03.jpg'}
for v in vs:
    c=C[v]; wh=V[v]['wh']; o,R,f=cam(c[:6]); k=1.5; d=(Vt-o)@np.array(R).T; d=d if abs(np.linalg.det(np.array(R)))>.5 else d; z=d[...,2]; ok=(z>.5).all(1); P=(np.stack([proj(c,Vt[ok].reshape(-1,3),wh)],0).reshape(-1,3,2)*k); N=np.cross(Vt[ok][:,1]-Vt[ok][:,0],Vt[ok][:,2]-Vt[ok][:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; N*=np.where(((Vt[ok].mean(1)-o)*N).sum(1)>0,-1,1)[:,None]; L=np.array([.5,-.45,.74]); sh=.45+.25*N[:,2].clip(0)+.5*(N@L).clip(0); col=np.clip(quick.COL[Ct[ok]]*(sh*(.85+.3*Rt[ok]))[:,None],0,255); im=np.full((int(wh[1]*k),int(wh[0]*k),3),(190,175,150),np.uint8)
    for i in np.argsort(-z[ok].mean(1)): cv2.fillConvexPoly(im,np.round(P[i]*8).clip(-1e6,1e6).astype(np.int32),col[i][::-1].tolist(),cv2.LINE_AA,3)
    ph=cv2.resize(cv2.imread(S+'/ref/na/'+F[v]),(im.shape[1],im.shape[0])); ims.append(np.hstack([ph,im]))
w=max(i.shape[1] for i in ims); cv2.imwrite(out,np.vstack([np.pad(i,((0,0),(0,w-i.shape[1]),(0,0))) for i in ims]),[1,88])
