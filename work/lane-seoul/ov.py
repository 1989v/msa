"""ov.py site lat lon half img out : draw the mapped rings over an aerial screen (view only)"""
import sys,json,math,numpy as np; from PIL import Image,ImageDraw
site,la,lo,h,img,out=sys.argv[1],*map(float,sys.argv[2:5]),*sys.argv[5:7]
d=json.load(open(f'../../public/dioramas/tours/{site}.json')); O=d.get('origin') or d.get('center'); print(list(d)[:20],O)
L0,G0=37.5726489283,126.9769547555
im=Image.open(img).convert('RGB'); w=im.size[0]; dr=ImageDraw.Draw(im); cx=(lo-G0)*111320*math.cos(math.radians(L0)); cy=(la-L0)*111320
def g(p): return ((p[0]-cx+h)/(2*h)*w,(h-(p[1]-cy))/(2*h)*w)
def rings(o):
    r=o.get('ring') or o.get('rings') or o.get('outline') or o.get('path') or o.get('line'); 
    if not r: return []
    return [r] if not isinstance(r[0],list) else r
C={'buildings':(255,40,40),'roads':(255,255,0),'areas':(0,255,0),'water':(0,120,255)}
for k,v in d.items():
    if not isinstance(v,list) or not v or not isinstance(v[0],dict): continue
    print(k,len(v),v[0].keys())
    for o in v:
        for r in rings(o):
            try: P=np.array(r,float).reshape(-1,2)*[1,-1]
            except Exception: continue
            dr.line([g(p) for p in P],fill=C.get(k,(255,0,255)),width=2)
im.save(out,quality=88)
