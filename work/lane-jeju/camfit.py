"""draw map lines over a photograph with a camera, to find where the picture was taken: camfit.py <photo> <out> ex ey ez heading pitch hfov"""
import sys,json,os,numpy as np; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from PIL import Image,ImageDraw
def cam(e,hd,pt,fov,W,H):
    h,p=np.radians(hd),np.radians(pt); F=np.array([np.sin(h)*np.cos(p),np.cos(h)*np.cos(p),-np.sin(p)]); R=np.array([np.cos(h),-np.sin(h),0]); U=np.cross(R,F); f=W/2/np.tan(np.radians(fov)/2)
    def pr(P):
        d=np.asarray(P,float)-e; z=d@F; return np.c_[W/2+f*(d@R)/np.maximum(z,1e-3),H/2-f*(d@U)/np.maximum(z,1e-3)],z>1
    return pr
def draw(photo,out,e,hd,pt,fov,lines):
    im=Image.open(photo).convert('RGB'); pr=cam(np.array(e,float),hd,pt,fov,*im.size); g=ImageDraw.Draw(im)
    for L,c in lines:
        q,ok=pr(L)
        for i in range(len(q)-1):
            if ok[i] and ok[i+1] and np.abs(q[i:i+2]).max()<5000: g.line([tuple(q[i]),tuple(q[i+1])],fill=c,width=2)
    im.save(out)
