# mapview.py site out.png x0 y0 x1 y1 : areas, paths, buildings, trees with a metre grid
import json,os,sys,numpy as np,cv2
sid,out=sys.argv[1:3]; x0,y0,x1,y1=map(float,sys.argv[3:7]); s=1500/max(x1-x0,y1-y0); W,H=int((x1-x0)*s),int((y1-y0)*s); im=np.full((H,W,3),255,np.uint8); px=lambda q:np.round((np.asarray(q,float).reshape(-1,2)-(x0,y0))*(s,-s)+(0,H)).astype(np.int32)
d=json.load(open(f'../../public/dioramas/tours/{sid}.json')); x=json.load(open(os.environ['DIORAMA_OSMX']+f'/{sid}.json')); C=dict(water=(240,200,140),forest=(140,200,140),grass=(210,240,210),wetland=(170,220,220),farmland=(190,225,240),precinct=None,pitch=(200,200,230),parking=(215,215,215)); fl=lambda q:np.array(q,float).reshape(-1,2)*[1,-1]
for k in('farmland','grass','wetland','forest','water','parking','pitch'):
    for a in d['areas']:
        if a['kind']==k: q=fl(a['ring']); cv2.fillPoly(im,[px(q)],C[k]); cv2.polylines(im,[px(q)],True,(120,120,120),1); cv2.putText(im,a['osm'][-5:],tuple(int(v) for v in px([q.mean(0)])[0]),0,.4,(0,120,0),1)
    for a in x['areas']:
        if a['kind']==k: cv2.polylines(im,[px(a['ring'])],True,tuple(int(v*.6) for v in C[k]),2)
for p in d['paths']:
    q=fl(p['line']); cv2.polylines(im,[px(q)],False,(60,60,200) if p['kind'] in('footway','path','pedestrian','steps') else (150,150,150),1+(p['kind']not in('footway','path')))
    m=q[len(q)//2]; cv2.putText(im,p['osm'][-4:],tuple(int(v) for v in px([m])[0]),0,.33,(160,60,160),1)
for b in d['buildings']: cv2.fillPoly(im,[px(fl(b['ring']))],(90,90,90))
for l in x['lines']: cv2.polylines(im,[px(l['line'])],False,(220,120,0),1)
for t in x['trees']: cv2.circle(im,tuple(int(v) for v in px([t[:2]])[0]),3,(0,130,0),-1)
g=50 if max(x1-x0,y1-y0)<=900 else 100
for v in range(int(np.ceil(x0/g)*g),int(x1)+1,g): cv2.line(im,tuple(map(int,px([(v,y0)])[0])),tuple(map(int,px([(v,y1)])[0])),(225,225,225) if v else (0,0,0),1); cv2.putText(im,str(v),(int(px([(v,y0)])[0][0])+2,H-4),0,.4,(0,0,0),1)
for v in range(int(np.ceil(y0/g)*g),int(y1)+1,g): cv2.line(im,tuple(map(int,px([(x0,v)])[0])),tuple(map(int,px([(x1,v)])[0])),(225,225,225) if v else (0,0,0),1); cv2.putText(im,str(v),(2,int(px([(x0,v)])[0][1])-2),0,.4,(0,0,0),1)
cv2.imwrite(out,im)
