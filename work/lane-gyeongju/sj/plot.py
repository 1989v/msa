"""plan of the square with what the map and the region file hold: plot.py out.png [x0 y0 x1 y1]"""
import sys,os,json,numpy as np; from PIL import Image,ImageDraw,ImageFont
S=os.environ['S']+'/sj'; b=list(map(float,sys.argv[2:6])) if len(sys.argv)>5 else [-520,-450,560,520]; k=1800/max(b[2]-b[0],b[3]-b[1]); im=Image.new('RGB',(int((b[2]-b[0])*k),int((b[3]-b[1])*k)),'white'); d=ImageDraw.Draw(im); P=lambda q:[((x-b[0])*k,(b[3]-y)*k) for x,y in np.asarray(q,float)[:,:2]]; ft=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',13)
s=json.load(open('../../public/dioramas/tours/tour-126080.json')); ex=json.load(open(os.environ['DIORAMA_OSMX']+'/tour-126080.json')); RG=json.load(open('regions/songjeong.json')) if os.path.exists('regions/songjeong.json') else {}
for a in ex['areas']:
    if a['kind']=='beach': d.polygon(P(np.array(a['ring']).reshape(-1,2)),fill=(245,230,180))
for v in np.arange(-500,600,50): d.line(P([(v,-500),(v,600)]),fill=(225,225,225)); d.line(P([(-600,v),(600,v)]),fill=(225,225,225)); d.text(P([(v,b[1]+8)])[0],str(int(v)),fill='gray',font=ft); d.text(P([(b[0],v)])[0],str(int(v)),fill='gray',font=ft)
for p in s['paths']: q=np.array(p['line']).reshape(-1,2)*[1,-1]; d.line(P(q),fill='orange' if p['kind'] in('secondary','tertiary','primary') else (200,160,90),width=max(2,int({'secondary':14,'tertiary':9,'primary':18}.get(p['kind'],4)*k)) ); d.text(P([q[len(q)//2]])[0],p['osm'][-4:],fill='brown',font=ft)
for l in ex['lines']: d.line(P(l['line']),fill={'coastline':'blue','rail':'black'}.get(l['kind'],'red'),width=2)
for a in s['areas']: d.line(P(np.array(a['ring']).reshape(-1,2)*[1,-1]),fill='green'); d.text(P(np.array(a['ring']).reshape(-1,2)[:1]*[1,-1])[0],a['osm'][-5:]+a['kind'],fill='green',font=ft)
for h in s['buildings']: q=np.array(h['ring']).reshape(-1,2)*[1,-1]; d.polygon(P(q),outline='black',fill=(210,210,230)); d.text(P([q.mean(0)])[0],h['osm'][-4:],fill='black',font=ft)
def deep(a,c):
    if isinstance(a,dict):
        if 'q' in a and np.ndim(a['q'])==2: yield np.asarray(a['q'],float)[:,:2]+c
        for v in a.values(): yield from deep(v,c)
    elif isinstance(a,(list,tuple)):
        for v in a:
            if isinstance(v,(dict,list,tuple)): yield from deep(v,c)
for w in RG.get('works',[]):
    for q in deep(w.get('args',{}),w['at']): d.line(P(np.r_[q,q[:1]]),fill='magenta',width=2)
    d.text(P([w['at']])[0],w['id'][3:],fill='purple',font=ft)
im.save(f'{S}/{sys.argv[1]}'); print(im.size)
