"""lay.py site x0 y0 x1 y1 : footprints, walls, points, waters and paths inside a box, one line each; and ground heights"""
import sys,json,os,numpy as np,cv2; sys.path.insert(0,'.'); import land
t,*b=sys.argv[1:6]; x0,y0,x1,y1=map(float,b); hill='hill' in sys.argv
d=json.load(open(f'../../public/dioramas/tours/{t}.json')); ex=json.load(open(f"{os.environ['DIORAMA_OSMX']}/{t}.json")); inb=lambda r:((r[:,0]>x0)&(r[:,0]<x1)&(r[:,1]>y0)&(r[:,1]<y1)).any(); o=d['origin']
print('##',t,o)
for q in d['buildings']:
    r=np.array(q['ring'],float).reshape(-1,2)*[1,-1]
    if not inb(r): continue
    (cx,cy),(w,h),a=cv2.minAreaRect(r.astype(np.float32)); 
    if w<h: w,h,a=h,w,a+90
    n=(a+90+90)%180-90; f=cv2.contourArea(r.astype(np.float32))/max(w*h,1); print(f"{q['osm'].split('/')[-1]} {q.get('name') or '-'} {w:.1f}x{h:.1f} @{cx:.1f},{cy:.1f} normal {n:.0f}/{(n+180) if n<=0 else n-180:.0f}"+(f' fill {f:.2f}' if f<.88 else ''))
R2=lambda r:' '.join(f'{x:.0f},{y:.0f}' for x,y in r[:14])
for l in ex['lines']:
    r=np.array(l['line'],float)
    if inb(r) and l['kind'] in('wall','city_wall','bridge','stream','gate'): print(l['kind'],l['osm'],R2(r))
for p in ex['points']:
    if inb(np.array([p['p']],float)): print('pt',p.get('name'),p.get('kind'),p['p'])
for a_ in d['areas']:
    r=np.array(a_['ring'],float).reshape(-1,2)*[1,-1]
    if inb(r) and a_['kind'] in('water','plaza','garden','wetland'): print(a_['kind'],a_.get('osm'),R2(r))
for p in d['paths']:
    r=np.array(p['line'],float).reshape(-1,2)*[1,-1]
    if inb(r): print('way',p['osm'],p['kind'],R2(r))
z=land.Relief(o['lat'],o['lon'],450,[],hill=hill); X=np.linspace(x0,x1,8); print('      '+' '.join(f'{x:6.0f}' for x in X))
for y in np.linspace(y1,y0,8): print(f'{y:5.0f} '+' '.join(f'{float(z.at(x,y)):6.1f}' for x in X))
