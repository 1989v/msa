import json,numpy as np; from PIL import Image,ImageDraw
from jd_solve3 import cams; s=json.load(open('jd_sizes3.json')); A,B,C=cams(s); np.set_printoptions(suppress=True,precision=2)
IM=dict(A='ref-jdc/big/f2.jpg',B='ref-jdc/j9.jpg',C='ref-jdc/big/f5.jpg'); CM=dict(A=A,B=B,C=C)
def flat(c,axis,val,a0,a1,z0,z1,ppm,out,flip=False,step=1,sub=0):
    im=np.asarray(Image.open(IM[c]).convert('RGB')); w,h=int((a1-a0)*ppm),int((z1-z0)*ppm); a,z=np.meshgrid(a0+(np.arange(w)+.5)/ppm,z1-(np.arange(h)+.5)/ppm)
    if flip: a=a0+a1-a
    P=np.stack([a,np.full_like(a,val),z] if axis==1 else [np.full_like(a,val),a,z],-1); q=CM[c](P); u=np.clip(np.round(q[...,0]).astype(int),0,im.shape[1]-1); v=np.clip(np.round(q[...,1]).astype(int),0,im.shape[0]-1); o=Image.fromarray(im[v,u]); D=ImageDraw.Draw(o)
    for x in np.arange(np.ceil(a0/step)*step,a1,step):
        k=(x-a0)*ppm; k=w-k if flip else k; D.line([(k,0),(k,h)],fill=(255,255,0) if abs(x/5-round(x/5))<1e-6 else (90,200,255)); D.text((k+2,2),f'{x:g}',fill=(255,0,0))
    for x in np.arange(np.ceil(z0/step)*step,z1,step): k=(z1-x)*ppm; D.line([(0,k),(w,k)],fill=(255,255,0) if abs(x/5-round(x/5))<1e-6 else (90,200,255)); D.text((2,k+1),f'{x:g}',fill=(255,0,0))
    o.save(out,quality=90); return o.size
def two(c1,p1,c2,p2):
    o1,d1=CM[c1].ray(*p1); o2,d2=CM[c2].ray(*p2); t=np.linalg.lstsq(np.stack([d1,-d2],1),o2-o1,rcond=None)[0]; a,b=o1+d1*t[0],o2+d2*t[1]; return ((a+b)/2).round(2),round(float(np.linalg.norm(a-b)),2)
