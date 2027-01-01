import numpy as np,cv2,sys,os
S=os.path.expanduser('~/.cache/msa-diorama/lane-gyeongju'); X=np.load(S+'/mg/sw_course.npy')
def view(eye,tgt,f,w=900,h=560):
    e=np.array(eye,float); d=np.array(tgt,float)-e; d/=np.linalg.norm(d); r=np.cross(d,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,d); im=np.full((h,w,3),255,np.uint8)
    P=X-e; dep=P@d; U=w/2+f*(P@r)/dep; V=h/2-f*(P@u)/dep; o=np.argsort(-dep)
    for i in o:
        j=(i+1)%len(X); c=int(np.clip((dep[i]-dep.min())/np.ptp(dep)*200,0,200)); cv2.line(im,(int(U[i]),int(V[i])),(int(U[j]),int(V[j])),(200-c//2,c,c),max(2,int(1.6*f/dep[i])))
    for i in range(0,len(X),20): cv2.putText(im,str(i),(int(U[i]),int(V[i])),0,.4,(0,0,255),1)
    return im
def plan(w=900,h=560):
    im=np.full((h,w,3),255,np.uint8); k=8.6; Q=X-(X.max(0)+X.min(0))/2
    for i in range(len(X)-1): cv2.line(im,(int(w/2+Q[i,0]*k),int(h/2-Q[i,1]*k)),(int(w/2+Q[i+1,0]*k),int(h/2-Q[i+1,1]*k)),(0,int(X[i,2]*11),120),3)
    for i in range(0,len(X),20): cv2.putText(im,'%d:%.0f'%(i,X[i,2]),(int(w/2+Q[i,0]*k),int(h/2-Q[i,1]*k)),0,.42,(0,0,255),1)
    return im
c=(X.max(0)+X.min(0))/2
a=plan(); b=view((44,10,1.6),(8,-4,11),470); d=view(c+[-95,70,32],c+[0,0,-2],1250); e=view(c+[75,25,48],c+[0,0,-2],900)
cv2.imwrite(S+'/sw/views.jpg',np.vstack([np.hstack([a,b]),np.hstack([d,e])]))
