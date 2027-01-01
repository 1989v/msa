import json,os,sys,numpy as np; from PIL import Image,ImageDraw,ImageFont
SS=json.load(open('../../public/dioramas/tours/tour-126081.json')); ex=json.load(open(os.environ['DIORAMA_OSMX']+'/tour-126081.json'))
x0,y0,x1,y1,k=[float(v) for v in sys.argv[1:6]]; W,H=int((x1-x0)*k),int((y1-y0)*k); im=Image.new('RGB',(W,H),(70,120,150)); d=ImageDraw.Draw(im); ft=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',13); P=lambda q:[((x-x0)*k,(y1-y)*k) for x,y in q]
f=lambda r:np.array(r).reshape(-1,2)*[1,-1]
be=next(a for a in ex['areas'] if a['kind']=='beach'); d.polygon(P(np.array(be['ring']).reshape(-1,2)),fill=(230,215,170))
co=[np.array(l['line']).reshape(-1,2) for l in ex['lines'] if l['kind']=='coastline']
for a in SS['areas']:
    q=f(a['ring']); d.polygon(P(q),fill=dict(grass=(150,190,110),forest=(70,130,70),parking=(150,150,160),plaza=(200,190,190)).get(a['kind'],(120,120,120)),outline=(0,0,0)); c=P([q.mean(0)])[0]; d.text(c,a['osm'][-4:],fill=(0,0,90),font=ft)
for p in SS['paths']:
    q=f(p['line']); kd=p['kind']; d.line(P(q),fill=dict(footway=(255,140,0),stream=(0,0,255),pedestrian=(200,0,200),service=(90,90,90),secondary=(220,0,0),tertiary=(220,60,60)).get(kd,(140,40,40)),width=3 if kd in('secondary','tertiary') else 2)
    m=q[len(q)//2]; 
    if x0<m[0]<x1 and y0<m[1]<y1 and np.hypot(*np.diff(q,axis=0).T).sum()>25: d.text(P([m])[0],p['osm'][-5:]+kd[:3]+(' '+str(p.get('lanes')) if p.get('lanes') else ''),fill=(0,0,0),font=ft)
for b in SS['buildings']: q=f(b['ring']); d.polygon(P(q),fill=(210,210,215),outline=(60,60,60)); d.text(P([q.mean(0)])[0],b['osm'][-5:],fill=(160,0,0),font=ft)
for l in co: d.line(P(l),fill=(255,255,255),width=2)
for v in range(int(x0//50*50),int(x1)+1,50): d.line(P([(v,y0),(v,y1)]),fill=(180,180,180)); d.text(P([(v,y1)])[0],str(v),fill=(255,255,255),font=ft)
for v in range(int(y0//50*50),int(y1)+1,50): d.line(P([(x0,v),(x1,v)]),fill=(180,180,180)); d.text(P([(x0,v)])[0],str(v),fill=(255,255,255),font=ft)
im.save(os.environ['S']+'/hb/c/map.png'); print(im.size)
