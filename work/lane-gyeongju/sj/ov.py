"""ov.py photo cams.json out [x0 y0 x1 y1 k]: mapped roads, shore and buildings drawn over a photograph"""
import sys,os,json,numpy as np; sys.path[:0]=['.',os.environ['S']+'/sj']; import pc,land; from PIL import Image,ImageDraw
n,cf,out=sys.argv[1:4]; cut=list(map(float,sys.argv[4:9])) if len(sys.argv)>8 else None
s=json.load(open('../../public/dioramas/tours/tour-126080.json')); ex=json.load(open(os.environ['DIORAMA_OSMX']+'/tour-126080.json')); o=s['origin']; hz=land.Relief(o['lat'],o['lon'],450.); Z=lambda x,y:max(float(hz.at(x,y))+hz.z0,1.)
p=json.load(open(pc.S+'/'+cf)); im=Image.open(pc.S+f'/m/{n}.jpg').convert('RGB'); W,H=im.size; k=cut[4] if cut else 1; x0,y0=cut[:2] if cut else (0,0)
if cut: im=im.crop(tuple(map(int,cut[:4]))); im=im.resize((int(im.width*k),int(im.height*k)),3)
d=ImageDraw.Draw(im)
def line(q,col,z=None,w=1):
    q=np.asarray(q,float); L=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; t=np.arange(0,L[-1],3.); q=np.c_[np.interp(t,L,q[:,0]),np.interp(t,L,q[:,1])]; h=[z if z is not None else Z(*a) for a in q]; u=pc.proj(p,np.c_[q,h],W,H); u=[((a-x0)*k,(b-y0)*k) if c>5 else None for a,b,c in u]
    for a,b in zip(u[:-1],u[1:]):
        if a and b and max(map(abs,a+b))<9000: d.line([a,b],fill=col,width=w)
for a in s['paths']: line(np.array(a['line']).reshape(-1,2)*[1,-1],'yellow' if a['kind'] in('secondary','tertiary') else 'orange',w=2)
for l in ex['lines']: line(l['line'],'cyan' if l['kind']=='coastline' else 'red',0. if l['kind']=='coastline' else None,2)
for a in ex['areas']:
    if a['kind']=='beach': line(np.array(a['ring']).reshape(-1,2),'magenta',None,2)
for b in s['buildings']:
    q=np.array(b['ring']).reshape(-1,2)*[1,-1]; z=Z(*q.mean(0)); h=(b.get('levels') or 2)*3.1+1.5; line(q,'lime',z); line(q,'lime',z+h); [line([c,c+[.01,0]],'lime',z) for c in q[:1]]
    for c in q: u=pc.proj(p,[[*c,z],[*c,z+h]],W,H); u[:,2].min()>5 and d.line([((u[0,0]-x0)*k,(u[0,1]-y0)*k),((u[1,0]-x0)*k,(u[1,1]-y0)*k)],fill='lime')
im.save(pc.S+f'/{out}.jpg',quality=88); print(im.size)
