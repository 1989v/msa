"""ov2.py site lat lon half img out x0 y0 x1 y1 : mapped rings (north up) over an aerial screen, crop in metres from its centre"""
import sys,json,math; from PIL import Image,ImageDraw
site,la,lo,h,img,out=sys.argv[1],*map(float,sys.argv[2:5]),*sys.argv[5:7]; C=list(map(float,sys.argv[7:11]))
d=json.load(open(f'../../public/dioramas/tours/{site}.json')); O=d.get('origin') or d.get('center'); print(O,{k:(len(v) if hasattr(v,'__len__') else v) for k,v in d.items()})
L0,G0=(O['lat'],O['lon']) if isinstance(O,dict) else O
im=Image.open(img).convert('RGB'); w=im.size[0]; dr=ImageDraw.Draw(im); cx=(lo-G0)*111320*math.cos(math.radians(L0)); cy=(la-L0)*111320; print('centre',cx,cy)
g=lambda p:((p[0]-cx+h)/(2*h)*w,(h-(p[1]-cy))/(2*h)*w)
col=dict(buildings=(255,40,40),roads=(255,255,0),areas=(0,255,0))
for k,v in d.items():
    if not isinstance(v,list) or not v or not isinstance(v[0],dict): continue
    print(k,v[0].keys())
    for o in v:
        r=next((o[q] for q in('ring','rings','outline','path','line','points') if o.get(q)),None)
        if not r: continue
        if not isinstance(r[0],(list,tuple)): r=[r[i:i+2] for i in range(0,len(r),2)]
        if isinstance(r[0][0],(list,tuple)): rs=r
        else: rs=[r]
        for q in rs:
            P=[g((p[0],SG*p[1])) for p in q] if (SG:=-1 if '-y' in sys.argv else 1) else 0; dr.line(P+([P[0]] if k!='roads' else []),fill=col.get(k,(255,0,255)),width=2)
if C: im=im.crop((*map(int,((C[0]+h)/(2*h)*w,(C[1]+h)/(2*h)*w)),*map(int,((C[2]+h)/(2*h)*w,(C[3]+h)/(2*h)*w)))); im=im.resize((1400,int(1400*im.size[1]/im.size[0])))
im.save(out,quality=90)
