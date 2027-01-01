"""plan of the scene: python plan_.py x0 y0 x1 y1 px out.jpg ; outlines with their numbers, paths, areas, coast, contours"""
import json,os,sys,numpy as np,cv2
sys.path[:0]=['.']; import land
x0,y0,x1,y1=map(float,sys.argv[1:5]); W=int(sys.argv[5]); out=sys.argv[6]; k=W/(x1-x0); Hh=int((y1-y0)*k); SID='tour-2606216'
d=json.load(open(f'../../public/dioramas/tours/{SID}.json')); ex=json.load(open(f"{os.environ['DIORAMA_OSMX']}/{SID}.json")); im=np.full((Hh,W,3),255,np.uint8); P=lambda q:np.round(np.c_[(np.asarray(q,float)[:,0]-x0)*k,(y1-np.asarray(q,float)[:,1])*k]).astype(np.int32)
f=lambda q:np.asarray(q,float).reshape(-1,2)*[1,-1]; O=d['origin']; rel=land.Relief(O['lat'],O['lon'],650,hill=True); print('z0',rel.z0)
for a in d['areas']: cv2.fillPoly(im,[P(f(a['ring']))],dict(water=(240,210,170),forest=(200,235,200),wood=(200,235,200),parking=(225,225,225)).get(a['kind'],(225,245,235)))
for a in d['areas']: q=P(f(a['ring'])); cv2.polylines(im,[q],True,(150,190,150),1); c=q.mean(0).astype(int); cv2.putText(im,a['kind'][:6]+' '+str(a.get('osm',''))[-4:],tuple(int(v) for v in c),0,.38,(90,140,90),1)
for p in d['paths']: cv2.polylines(im,[P(f(p['line']))],False,(120,120,220) if p['kind'] in('primary','trunk','secondary','tertiary') else (190,160,120),2 if p['kind'] in('primary','trunk') else 1)
for l in ex['lines']: cv2.polylines(im,[P(l['line'])],False,dict(coastline=(255,120,0)).get(l['kind'],(160,0,160)),2)
for a in ex['areas']: cv2.polylines(im,[P(a['ring'])],True,(0,160,200),1)
for b in d['buildings']:
    q=P(f(b['ring'])); cv2.fillPoly(im,[q],(170,170,245)); cv2.polylines(im,[q],True,(0,0,160),1); c=q.mean(0).astype(int); cv2.putText(im,b['osm'][-4:],(int(c[0])-14,int(c[1])+4),0,.42,(0,0,0),1)
for x in np.arange(np.ceil(x0/50)*50,x1,50): X=int((x-x0)*k); cv2.line(im,(X,0),(X,Hh),(215,215,215),1); cv2.putText(im,str(int(x)),(X+2,12),0,.4,(0,0,255),1)
for y in np.arange(np.ceil(y0/50)*50,y1,50): Y=int((y1-y)*k); cv2.line(im,(0,Y),(W,Y),(215,215,215),1); cv2.putText(im,str(int(y)),(2,Y-2),0,.4,(0,0,255),1)
gx,gy=np.meshgrid(np.arange(x0,x1,50),np.arange(y0,y1,50))
for x,y in zip(gx.ravel()+25,gy.ravel()+25): cv2.putText(im,f'{float(rel.at(x,y))-float(-rel.z0):.0f}' if 0 else f'{float(rel.at(x,y))+rel.z0:.0f}',(int((x-x0)*k),int((y1-y)*k)),0,.36,(0,110,0),1)
cv2.imwrite(out,im,[1,90]); print(im.shape)
