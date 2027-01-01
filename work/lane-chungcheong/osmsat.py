"""python osmsat.py <site> lat,lon <sat.jpg> x0 y0 x1 y1 out.jpg : the map's paths and areas drawn over a satellite cut made by satv.py, with a metre grid"""
import sys,json,numpy as np
from PIL import Image,ImageDraw
site,ll,f,x0,y0,x1,y1,out=sys.argv[1:9]; x0,y0,x1,y1=map(float,(x0,y0,x1,y1)); im=Image.open(f).convert('RGB'); w,h=im.size; P=lambda q:[((a-x0)/(x1-x0)*w,(y1-b)/(y1-y0)*h) for a,b in q]; d=ImageDraw.Draw(im); t=json.load(open(f'../../public/dioramas/tours/{site}.json')); R=lambda q:np.array(q,float).reshape(-1,2)*[1,-1]
s=10 if x1-x0<320 else 50
for v in np.arange(np.ceil(x0/s)*s,x1,s): d.line(P([(v,y0),(v,y1)]),fill=(255,255,255) if v%(s*5)==0 else (150,150,150),width=1); d.text(P([(v,y1)])[0],str(int(v)),fill='yellow')
for v in np.arange(np.ceil(y0/s)*s,y1,s): d.line(P([(x0,v),(x1,v)]),fill=(255,255,255) if v%(s*5)==0 else (150,150,150),width=1); d.text(P([(x0,v)])[0],str(int(v)),fill='yellow')
C={'water':(0,255,255),'grass':(0,255,0),'parking':(255,255,0),'pedestrian':(255,0,255)}
for a in t['areas']: q=R(a['ring']); d.line(P(np.r_[q,q[:1]]),fill=C.get(a['kind'],(255,128,0)),width=2)
for p in t['paths']: d.line(P(R(p['line'])),fill={'footway':(255,80,80),'cycleway':(255,160,0),'path':(255,80,200)}.get(p['kind'],(255,255,255)),width=2)
im.save(out); print(im.size,{a['kind'] for a in t['areas']},{p['kind'] for p in t['paths']})
