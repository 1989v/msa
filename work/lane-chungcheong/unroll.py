import cv2,os,numpy as np; from fitna import *
x=np.load(S+'/fitna.npz')['x']; T,C,h,s,zh,zb=res(x,True); X='/private/tmp/claude-501/s/530539955265/scratchpad/'; R=S+'/ref/na/'
F={'a':'w4/03.jpg','b':'w4/27.jpg','c':'w3/04.jpg','d':'w5/03.jpg'}
def wall(v,w,m,s0,s1,z1,out,step=5):
    im=cv2.imread(R+F[v]); p=T[w][0][:,:2]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; n=int((s1-s0)*m); q=np.c_[np.interp(np.linspace(s0,s1,n),L,p[:,0]),np.interp(np.linspace(s0,s1,n),L,p[:,1])]; zz=np.linspace(z1,-1,int((z1+1)*m))
    P=np.concatenate([np.repeat(q[None],len(zz),0),np.repeat(zz[:,None,None],n,1)],2).reshape(-1,3); u=proj(C[v],P,V[v]['wh']).reshape(len(zz),n,2).astype(np.float32); o=cv2.remap(im,u[...,0],u[...,1],cv2.INTER_CUBIC); o=cv2.convertScaleAbs(o,alpha=1.3,beta=10)
    for a in np.arange(np.ceil(s0/step)*step,s1,step): cv2.line(o,(int((a-s0)*m),0),(int((a-s0)*m),8),(0,255,255),2); cv2.putText(o,str(int(a)),(int((a-s0)*m)+2,12),0,.4,(0,255,255),1)
    for a in range(0,int(z1),2): yy=int((z1-a)*m); cv2.line(o,(0,yy),(10,yy),(0,255,255),2); cv2.putText(o,str(a),(12,yy+4),0,.4,(0,255,255),1)
    cv2.imwrite(X+out,o); print(w,'length',L[-1].round(1),o.shape)
if __name__=='__main__':
    wall('b','NE',18,10,110,31,'u1.jpg'); wall('c','NW',20,66,144,31,'u2.jpg'); wall('d','NW',20,55,115,31,'u3.jpg'); wall('b','S',18,70,160,20,'u4.jpg')
