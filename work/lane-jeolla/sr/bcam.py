import numpy as np
f=35/36*6240*1280/5070; cx,cy=640.,447.; D=35.; p=np.radians(10.3); EYE=1.55
def proj(P):
    P=np.asarray(P,float); d=P-np.array([0,-D,EYE]); c,s=np.cos(p),np.sin(p); F=d[...,1]*c+d[...,2]*s; U=-d[...,1]*s+d[...,2]*c; return np.stack([cx+f*d[...,0]/F,cy-f*U/F],-1)
def rays(u,v):
    a=(u-cx)/f; b=(cy-v)/f; c,s=np.cos(p),np.sin(p); d=np.stack([a,c-b*s,s+b*c],-1); return np.array([0,-D,EYE]),d/np.linalg.norm(d,axis=-1,keepdims=True)
