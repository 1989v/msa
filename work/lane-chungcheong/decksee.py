import cv2; from castna import *; import glasshouse as G
X='/private/tmp/claude-501/s/530539955265/scratchpad/'; c=cv2.imread(S+'/ref/na/w3/04.jpg'); d=cv2.imread(S+'/ref/na/w5/03.jpg'); w=G.petal('NW')
def over(im,v,k,box):
    im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
    for z,col in((19.15,(0,0,255)),(20.35,(0,255,255)),(22.,(0,255,0))):
        for P in OUT(z): cv2.polylines(im,[(proj(C[v],P,V[v]['wh'])*k).astype(int)],False,col,1)
    x0,y0,x1,y1=[int(q*k) for q in box]; return im[y0:y1,x0:x1]
import sys
s=np.arange(w.N+1)*w.len/w.N
def OUT(z):
    a,b,dep,pw=[float(q) for q in sys.argv[1:5]]; K=np.nonzero((s>a)&(s<b))[0]; B=w.E[K]-w.out[K]*.3; t=np.linspace(-1,1,len(K)); D=dep*np.clip(1-np.abs(t)**pw,0,1)+.6; F=B+w.out[K]*D[:,None]; return [np.c_[F+O,np.full(len(F),z)]]
A=over(c,'c',8,(20,185,130,270)); B=over(d,'d',4,(120,90,420,200)); sat=cv2.imread(S+'/ref/na/satA.jpg'); F=OUT(20.)[0]; q=F[:,:2]+np.array(s_:=globals()['g'] and [0,0]); 
Wd=max(A.shape[1],B.shape[1]); cv2.imwrite(X+'deck.jpg',np.vstack([np.pad(i,((0,0),(0,Wd-i.shape[1]),(0,0))) for i in(A,B)]))
