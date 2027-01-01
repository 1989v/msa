"""python cmp.py <shot folder> n7 d1 … : the photograph bent into the frame of the picture taken from the same spot, beside it and laid over it"""
import sys; from meas import *
import cv2; WH.setdefault('d3',(cv2.imread('o/d3.jpg').shape[1],cv2.imread('o/d3.jpg').shape[0]))
ALIAS=dict(d1a='d1',d1b='d1',n7a='n7',n7b='n7',n7c='n7',t1a='t1',d3w='d3',d3s='d3',d3t='d3',d3h='d3',t1w='t1',t1b='t1',t1h='t1',t1g='t1')
J={l.split('=')[0]:l.split('=')[1].strip().lstrip('!') for l in open('jobs.txt')}
def warp(n,W=1500,Hh=900):
    v=J[n]; n=ALIAS.get(n,n); v=v.split(':'); q=np.array([float(x) for x in v[0].split(',')]); e,t=q[:3],q[3:]; fov=float(v[3]); F=(t-e)/np.linalg.norm(t-e); R=np.cross(F,[0,0,1]); R/=np.linalg.norm(R); U=np.cross(R,F); f=Hh/2/np.tan(np.radians(fov/2)); im=cv2.imread(f'o/{n}.jpg' if os.path.exists(f'o/{n}.jpg') else f'n/{n[1:].zfill(2)}.jpg')
    P=np.float32([(W*a,Hh*b) for a,b in((.1,.1),(.9,.1),(.9,.9),(.1,.9))]); D=[F+R*(x-W/2)/f-U*(y-Hh/2)/f for x,y in P]; c=CAM[n]; Q=proj(c,np.array([c[:3]+d_*100 for d_ in D]),WH[n]).astype(np.float32); k=im.shape[1]/WH[n][0]; return cv2.warpPerspective(im,cv2.getPerspectiveTransform(Q*k,P),(W,Hh),flags=cv2.INTER_AREA,borderValue=(60,60,60)),np.linalg.norm(c[:3]-e)
if __name__=='__main__':
    d=sys.argv[1]
    for n in sys.argv[2:]:
        p,off=warp(n); m=cv2.imread(f'{d}/{n}.jpg'); cv2.imwrite(f'{d}/cmp_{n}.jpg',np.hstack([p,m]),[1,90]); cv2.imwrite(f'{d}/mix_{n}.jpg',cv2.addWeighted(p,.5,m,.5,0),[1,90]); print(n,'eye differs by',round(float(off),2))
