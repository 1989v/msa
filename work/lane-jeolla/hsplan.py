"""python hsplan.py <out.jpg> x0 y0 x1 y1 [px/m] : fortress lines, named buildings and water of the Suwon scene"""
import json,os,sys,numpy as np,cv2,place
B=os.path.expanduser('~/.cache/msa-diorama'); d=json.load(open(f'{B}/osmx/tour-125555.json')); m=json.load(open(f'{place.MAPS}/tour-125555.json'))
o=sys.argv[1]; x0,y0,x1,y1=map(float,sys.argv[2:6]); k=float(sys.argv[6]) if len(sys.argv)>6 else 1.
im=np.full((int((y1-y0)*k),int((x1-x0)*k),3),255,np.uint8); P=lambda q:np.round(np.c_[(np.asarray(q,float)[:,0]-x0)*k,(y1-np.asarray(q,float)[:,1])*k]).astype(np.int32)
import land
for b in m['buildings']:
    q=land.ring(b['ring']) if 'ring' in b else None
    if q is None: continue
    cv2.fillPoly(im,[P(q)],(205,190,170) if b.get('name') else (232,232,232)); cv2.polylines(im,[P(q)],True,(120,100,80) if b.get('name') else (200,200,200),1)
for a in d['areas']+m.get('areas',[]):
    if a.get('kind')=='water': cv2.polylines(im,[P(land.ring(a['ring']))],True,(220,120,0),2)
for p in m.get('roads',m.get('paths',[])): cv2.polylines(im,[P(land.ring(p['line']))],False,(180,215,180),1)
for l in d['lines']:
    q=np.array(l['line'],float)
    if l['kind']=='city_wall':
        cv2.polylines(im,[P(q)],False,(0,0,200),2)
        for p in P(q): cv2.circle(im,tuple(int(v) for v in p),2,(0,0,0),-1)
    elif l['kind']=='wall': cv2.polylines(im,[P(q)],False,(0,140,140),1)
cv2.imwrite(o,im)
if __name__=='__main__':
    for b in m['buildings']:
        q=land.ring(b['ring']); c=q.mean(0)
        if x0<c[0]<x1 and y0<c[1]<y1 and (b.get('name') or (b.get('tags') or {}).get('historic')): r=cv2.minAreaRect(q.astype(np.float32)); print(b['osm'],b.get('name'),np.round(c,1),'size',np.round(r[1],1),round(r[2],1),len(q),b.get('h'))
print(m.keys())
