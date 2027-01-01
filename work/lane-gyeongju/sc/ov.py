"""ov.py: mapped lines drawn on the aerial picture at chosen heights"""
import sys,os,json,numpy as np,cv2; S=os.environ['S']; sys.path[:0]=[S]; from solve import *
WH=(4000,2250); p=np.load(S+'/sc/c16.npy'); im=cv2.imread([f for f in __import__('glob').glob(S+'/sc2/w/016*')][0]); im=cv2.resize(im,WH)
SS=json.load(open('../../public/dioramas/tours/tour-2606216.json')); way=lambda k:np.array(next(q['line'] for q in SS['paths'] if q['osm']=='way/'+k),float).reshape(-1,2)*[1,-1]
def dense(q,s=3.): q=np.asarray(q,float); L=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; t=np.arange(0,L[-1],s); return np.c_[np.interp(t,L,q[:,0]),np.interp(t,L,q[:,1])]
def pl(q,z,c,w=3,lab=False):
    X=np.c_[q,np.broadcast_to(z,len(q))]; u=proj(p,X,WH); d=(X-p[:3])@axes(*p[3:6])[0]
    for i in range(len(u)-1):
        if min(d[i],d[i+1])>5: cv2.line(im,tuple(int(v) for v in u[i]),tuple(int(v) for v in u[i+1]),c,w,cv2.LINE_AA)
    if lab: [cv2.putText(im,f'{i}',tuple(int(v) for v in u[i]),0,1.2,(0,0,255),3) for i in range(0,len(u),5) if d[i]>5]
if __name__=='__main__':
    for z,c in((14,(255,0,0)),(18,(0,255,0)),(22,(0,255,255)),(26,(0,128,255)),(30,(0,0,255))):
        pl(dense(way('1019613624')),z,c); pl(dense(way('1249909673')),z,c,1)
    for z,c in((18,(0,255,0)),(22,(0,255,255)),(26,(0,128,255))): pl(dense(way('97801343')),z,c)
    cv2.imwrite(S+'/sc/ov1.jpg',im[850:1500,2000:3600]); cv2.imwrite(S+'/sc/ov2.jpg',cv2.resize(im[700:1900,0:1900],None,fx=.7,fy=.7))
