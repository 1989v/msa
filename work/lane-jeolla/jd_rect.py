"""look-only: flatten the photos onto wall planes with a metre grid"""
import json,numpy as np; from PIL import Image,ImageDraw
from jd_cam import Cam
d=json.load(open('jd_sizes.json')); A=Cam(d['xa'],d['ya'],d['za'],d['wa_'],d['pa'],d['ra'],d['fa'],1920,1322); B=Cam(d['xb'],d['yb'],d['zb'],d['wb_'],d['pb'],d['rb'],1263.2,960,640); C=Cam(d['xc'],d['yc3'],d['zc3'],d['wc3'],d['pc'],d['rc'],d['fc'],1920,1324)
def flat(cam,img,axis,val,a0,a1,z0,z1,ppm,out,flip=False,step=1):
    im=np.asarray(Image.open(img).convert('RGB')); w,h=int((a1-a0)*ppm),int((z1-z0)*ppm); a,z=np.meshgrid(a0+(np.arange(w)+.5)/ppm,z1-(np.arange(h)+.5)/ppm)
    if flip: a=a0+a1-a
    P=np.stack([a,np.full_like(a,val),z] if axis==1 else [np.full_like(a,val),a,z],-1); q=cam(P); u=np.clip(np.round(q[...,0]).astype(int),0,im.shape[1]-1); v=np.clip(np.round(q[...,1]).astype(int),0,im.shape[0]-1); o=Image.fromarray(im[v,u]); D=ImageDraw.Draw(o)
    for x in np.arange(np.ceil(a0),a1,step):
        k=(x-a0)*ppm; k=w-k if flip else k; D.line([(k,0),(k,h)],fill=(255,255,0) if x%5==0 else (90,200,255)); D.text((k+2,2),f'{x:g}',fill=(255,0,0))
    for x in np.arange(np.ceil(z0),z1,step): k=(z1-x)*ppm; D.line([(0,k),(w,k)],fill=(255,255,0) if x%5==0 else (90,200,255)); D.text((2,k+1),f'{x:g}',fill=(255,0,0))
    o.save(out,quality=90); print(out,o.size)
if __name__=='__main__':
    flat(A,'ref-jdc/big/f2.jpg',1,-19.3,-9.5,9.5,-.5,16,100,'ref-jdc/r_front.jpg'); flat(A,'ref-jdc/big/f2.jpg',1,-20.0,-5,5,12,33,80,'ref-jdc/r_tower.jpg'); flat(A,'ref-jdc/big/f2.jpg',1,-20.76,-4,4,-.5,9.5,150,'ref-jdc/r_porch.jpg')
    flat(B,'ref-jdc/j9.jpg',0,-7.84,-20,12,-1,8,55,'ref-jdc/r_side.jpg',flip=True); flat(B,'ref-jdc/j9.jpg',0,-3.8,-18,14,7,14,55,'ref-jdc/r_cler.jpg',flip=True)
