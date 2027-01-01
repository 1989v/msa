import sys; sys.path.insert(0,'~/.cache/msa-diorama/lane-seoul')
from silpose import *; from PIL import Image,ImageDraw
import json
SIZE=(3840,2560); p=np.load('~/.cache/msa-diorama/lane-seoul/lw_day2.npy'); R='~/.cache/msa-diorama/lane-seoul/'
def under(x,y,z):
    """ground point seen at a pixel, on the plane z"""
    c=p[:3]; yw,t,f=p[3:6]; F=np.array([np.cos(yw)*np.cos(t),np.sin(yw)*np.cos(t),np.sin(t)]); Ri=np.array([np.sin(yw),-np.cos(yw),0]); U=np.cross(Ri,F); d=F+Ri*(x-SIZE[0]/2)/f+U*(SIZE[1]/2-y)/f; k=(z-c[2])/d[2]; return c+d*k
def over(out,box,w,layers,grid=True):
    im=Image.open(R+'ref/lw/w_Lotte_World_day_view_2_jpg.jpg').convert('RGB').crop(box); k=w/im.width; im=im.resize((w,int(im.height*k)),3); D=ImageDraw.Draw(im)
    for L,z,c in layers:
        L=np.array(L,float); L=np.concatenate([np.linspace(a,b,max(2,int(np.hypot(*(b-a)[:2])/4))) for a,b in zip(L[:-1],L[1:])]); q=proj(p,np.c_[L[:,:2],np.full(len(L),z)],*SIZE); ok=[(float((x-box[0])*k),float((y-box[1])*k)) for x,y in q]
        for a,b in zip(ok[:-1],ok[1:]):
            if max(map(abs,(*a,*b)))<6000: D.line([a,b],fill=c,width=1)
    if grid:
        for x in range(0,w,200): D.line([(x,0),(x,12)],fill='yellow'); D.text((x+2,10),str(int(box[0]+x/k)),fill='yellow')
        for y in range(0,im.height,100): D.line([(0,y),(12,y)],fill='yellow'); D.text((14,y-5),str(int(box[1]+y/k)),fill='yellow')
    im.save(out,quality=92)
W=[xy(a['ring']) for a in d['areas'] if a['osm'].startswith('relation/9856886')]
if __name__=='__main__':
    print(len(W),[len(w) for w in W]); lay=[(w,z,c) for w in W for z,c in((0,'red'),(-4,'lime'),(-7,'cyan'))]
    roads=[(xy(q['line']),0,'white') for q in d['paths'] if q['kind'] in('primary','secondary','tertiary','busway')]
    over(R+'after/q1.jpg',(880,1560,2900,2560),1900,lay+roads)
