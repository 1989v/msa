# map of the DDP site, y north: ddmap.py out.png x0,y0,x1,y1 px-per-metre [ids]
import json,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
d=json.load(open('../../public/dioramas/tours/tour-2470006.json')); x0,y0,x1,y1=map(float,sys.argv[2].split(',')); k=float(sys.argv[3]); ids=len(sys.argv)>4
im=Image.new('RGB',(int((x1-x0)*k),int((y1-y0)*k)),'white'); D=ImageDraw.Draw(im); f=ImageFont.truetype('/System/Library/Fonts/AppleSDGothicNeo.ttc',12)
P=lambda r:[((r[i]-x0)*k,(y1+r[i+1])*k) for i in range(0,len(r),2)]
C={'plaza':'#eadfc8','grass':'#cfe6b8','water':'#9cc8ee','parking':'#ddd'}
for a in sorted(d['areas'],key=lambda a:a['kind']=='water'): D.polygon(P(a['ring']),fill=C.get(a['kind'],'#eee'),outline='#999')
for b in d['buildings']:
    p=P(b['ring']); D.polygon(p,fill='#c9c9d6',outline='#333')
    for h in b.get('holes') or []: D.polygon(P(h),fill='#fff',outline='#a33')
W={'primary':'#f2a33a','secondary':'#f5c86a','tertiary':'#f7dd9a','footway':'#d55','steps':'#a0f','pedestrian':'#e88'}
for p in d['paths']: D.line(P(p['line']),fill=W.get(p['kind'],'#888'),width=2)
for v in range(int(x0//20*20),int(x1)+1,20): X=(v-x0)*k; D.line([(X,0),(X,im.height)],fill='#dde' if v%100 else '#77a'); D.text((X+2,1),str(v),fill='blue')
for v in range(int(y0//20*20),int(y1)+1,20): Y=(y1-v)*k; D.line([(0,Y),(im.width,Y)],fill='#dde' if v%100 else '#77a'); D.text((1,Y+1),str(v),fill='blue')
if ids:
    for o in d['buildings']+d['areas']:
        q=np.array(P(o['ring'])); c=q.mean(0); D.text(tuple(c),(o.get('name') or '')+' '+o['osm'].split('/')[1],fill='#a00' if 'kind' in o and o['kind'] in C else '#000',font=f)
im.save(sys.argv[1]); print(im.size)
