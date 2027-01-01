import numpy as np,cv2,sys
S='~/.cache/msa-diorama/lane-jeolla/ref-cg/'
# position, heading and height; horizon row gives the tilt
CAM={'002':dict(f=2740,c=(30.5,-5.4,1.6),yaw=175.95,hor=673,W=1920,H=1280),'041':dict(f=3515,c=(-93.6,6.9,2.5),yaw=-3.3,hor=985,W=1920,H=1440)}
def px(n,X):
    c=CAM[n]; f=c['f']; y=np.radians(c['yaw']); pit=np.arctan((c['hor']-c['H']/2)/f); F=np.array([np.cos(pit)*np.cos(y),np.cos(pit)*np.sin(y),np.sin(pit)]); R=np.array([np.sin(y),-np.cos(y),0]); U=np.cross(R,F); d=np.asarray(X,float)-c['c']; z=d@F; return np.stack([c['W']/2+f*(d@R)/z,c['H']/2-f*(d@U)/z],-1)
if __name__=='__main__':
    n,o=sys.argv[1:3]; x0,x1,y0,y1,z0,z1,q=map(float,sys.argv[3:10])   # z at x=-90 and x=35
    m=cv2.imread(S+f'big/{n}.jpg'); xs=np.arange(x0,x1,1/q); ys=np.arange(y1,y0,-1/q); X,Y=np.meshgrid(xs,ys); Z=z0+(z1-z0)*(X+90)/125; p=px(n,np.stack([X,Y,Z],-1)).astype('float32'); w=cv2.remap(m,p[...,0],p[...,1],cv2.INTER_LINEAR)
    for v in range(int(np.ceil(x0/5)*5),int(x1)+1,5): cv2.line(w,(int((v-x0)*q),0),(int((v-x0)*q),w.shape[0]),(0,255,255) if v%10==0 else (60,140,100),1); cv2.putText(w,str(v),(int((v-x0)*q)+2,12),0,.42,(0,0,255),1)
    for v in range(int(np.ceil(y0/5)*5),int(y1)+1,5): cv2.line(w,(0,int((y1-v)*q)),(w.shape[1],int((y1-v)*q)),(0,255,255) if v%10==0 else (60,140,100),1); cv2.putText(w,str(v),(2,int((y1-v)*q)-2),0,.42,(0,0,255),1)
    cv2.imwrite(S+o,w); print(w.shape)
