import json,os,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
sid,x0,y0,x1,y1,out=sys.argv[1],*map(float,sys.argv[2:6]),sys.argv[6]; k=1500/max(x1-x0,y1-y0); W,H=int((x1-x0)*k),int((y1-y0)*k)
im=Image.new('RGB',(W,H),'white'); g=ImageDraw.Draw(im); f=ImageFont.load_default(13); P=lambda q:[((x-x0)*k,(y1-y)*k) for x,y in q]
d=json.load(open(f'../../public/dioramas/tours/{sid}.json')); R=lambda r:np.array(r,float).reshape(-1,2)*[1,-1]
C=dict(beach='#f3e6c0',park='#d8ecc8',garden='#d8ecc8',water='#cfe4f5',forest='#c5dfb5')
for a in d['areas']: g.polygon(P(R(a['ring'])),fill=C.get(a.get('kind'),'#eeeeee')); g.text(P([R(a['ring']).mean(0)])[0],str(a.get('kind')),fill='blue',font=f)
for p in d['paths']: q=R(p.get('line') or p.get('points') or p.get('ring') or p.get('path')); g.line(P(q),fill='#e08080',width=2)
for b in d['buildings']:
    q=R(b['ring']); g.line(P(np.r_[q,q[:1]]),fill='black',width=2); c=q.mean(0)
    if x0<c[0]<x1 and y0<c[1]<y1: g.text(P([c])[0],f"{b['osm'][4:]}\n{b.get('height') or '-'}/{b.get('levels') or '-'} {b['kind'][:6]}",fill='black',font=f,anchor='mm')
for x in open('landmarks.json'):
    if sid not in x: continue
    l=json.loads(x.strip().rstrip(',').rstrip(']') if x.strip().endswith('}]') else x.strip().rstrip(','))
    if 'ring' not in l['args']: continue
    q=np.array(l['args']['ring'])+l['from'][1:]; g.line(P(np.r_[q,q[:1]]),fill='blue',width=2); [g.text(p,str(i),fill='green',font=f) for i,p in enumerate(P(q))]
for v in range(int(x0//50*50),int(x1),50): g.line(P([(v,y0),(v,y1)]),fill='#dddddd'); g.text(P([(v,y1)])[0],str(v),fill='gray',font=f)
for v in range(int(y0//50*50),int(y1),50): g.line(P([(x0,v),(x1,v)]),fill='#dddddd'); g.text(P([(x0,v)])[0],str(v),fill='gray',font=f)
im.save(out); print(d['paths'][0].keys(),{a.get('kind') for a in d['areas']})
