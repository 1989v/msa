"""lp.py site F cx cy : footprints in a turned frame (a = left hand, b = front), corner by corner, and a picture"""
import sys,json,os,numpy as np,cv2; sys.path.insert(0,os.environ['T'])
site,F,cx,cy,a0,a1,b0,b1=sys.argv[1],*map(float,sys.argv[2:9]); out=sys.argv[9]
d=json.load(open(f'../../public/dioramas/tours/{site}.json')); ex=json.load(open(f"{os.environ['DIORAMA_OSMX']}/{site}.json"))
f=np.array([np.cos(np.radians(F)),np.sin(np.radians(F))]); u=np.array([-f[1],f[0]]); L=lambda r:np.c_[(r-[cx,cy])@u,(r-[cx,cy])@f]
K=float(min(2200/(a1-a0),2200/(b1-b0))); im=np.full((int((b1-b0)*K),int((a1-a0)*K),3),255,np.uint8); px=lambda q:((q-[a0,b0])*K).astype(np.int32)
for a in d['areas']:
    q=L(np.array(a['ring'],float).reshape(-1,2)*[1,-1]); c={'water':(240,190,120),'plaza':(225,225,235)}.get(a['kind']); 
    if c: cv2.fillPoly(im,[px(q)],c)
for p in d['paths']: cv2.polylines(im,[px(L(np.array(p['line'],float).reshape(-1,2)*[1,-1]))],False,(200,200,200),2)
for q in d['buildings']:
    r=L(np.array(q['ring'],float).reshape(-1,2)*[1,-1]); r=r[:-1] if np.allclose(r[0],r[-1]) else r
    if not ((r[:,0]>a0)&(r[:,0]<a1)&(r[:,1]>b0)&(r[:,1]<b1)).any(): continue
    print(q['osm'].split('/')[-1],q.get('name') or '-',' '.join(f'{x:.1f},{y:.1f}' for x,y in r)); cv2.polylines(im,[px(r)],True,(0,0,0),3); c=px(r.mean(0)[None])[0]; cv2.putText(im,q['osm'][-4:],tuple(int(v) for v in c-[30,0]),0,.8,(0,0,220),2)
for l in ex['lines']:
    if l['kind'] in('wall','fence','hedge','stream','bridge','gate'): r=L(np.array(l['line'],float)); cv2.polylines(im,[px(r)],False,{'wall':(0,0,255),'stream':(255,120,0)}.get(l['kind'],(0,160,0)),3); ((r[:,0]>a0)&(r[:,0]<a1)&(r[:,1]>b0)&(r[:,1]<b1)).any() and print(l['kind'],l['osm'],' '.join(f'{x:.1f},{y:.1f}' for x,y in r[:40]))
g=20
for x in np.arange(np.ceil(a0/g)*g,a1,g): cv2.line(im,tuple(map(int,px(np.array([x,b0])))),tuple(map(int,px(np.array([x,b1])))),(235,225,215),1); cv2.putText(im,f'{x:.0f}',(int((x-a0)*K),24),0,.7,(150,80,0),2)
for y in np.arange(np.ceil(b0/g)*g,b1,g): cv2.line(im,(0,int((y-b0)*K)),(im.shape[1],int((y-b0)*K)),(235,225,215),1); cv2.putText(im,f'{y:.0f}',(2,int((y-b0)*K)),0,.7,(150,80,0),2)
cv2.imwrite(out,im)
