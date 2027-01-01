import json,os,sys,numpy as np,cv2
d=json.load(open(os.environ['LANE_ROOT']+'/portal-fe/public/dioramas/tours/tour-132532.json')); X0,X1,Y0,Y1=map(float,sys.argv[2:6]); k=float(sys.argv[6]); R=lambda r:np.c_[r[::2],-np.asarray(r[1::2])]
P=lambda q:np.round(np.c_[(q[:,0]-X0)*k,(Y1-q[:,1])*k]).astype(np.int32); im=np.full((int((Y1-Y0)*k),int((X1-X0)*k),3),255,np.uint8)
for a in d['areas']: cv2.fillPoly(im,[P(R(a['ring']))],(225,240,225))
for p in d['paths']:
    q=P(R(p['line'] if 'line' in p else p['points'])); cv2.polylines(im,[q],False,(200,160,60) if p['kind'] in('footway','pedestrian','path','steps') else (60,60,220),2); c=q[len(q)//2]; cv2.putText(im,p['osm'][-4:]+(p.get('name') or '').encode('ascii','ignore').decode()+p['kind'][:4],tuple(map(int,c)),0,.4,(60,60,220),1)
for b in d['buildings']:
    q=P(R(b['ring'])); cv2.polylines(im,[q],True,(0,0,0) if b['kind']!='roof' else (255,0,255),2 if b['kind']!='roof' else 3); c=q.mean(0).astype(int); cv2.putText(im,b['osm'][-5:],(int(c[0])-18,int(c[1])),0,.42,(160,60,0),1)
for x in range(int(X0//50*50),int(X1),50): cv2.line(im,(int((x-X0)*k),0),(int((x-X0)*k),8),(0,0,0),1); cv2.putText(im,str(x),(int((x-X0)*k),20),0,.4,(0,0,0),1)
for y in range(int(Y0//50*50),int(Y1),50): cv2.line(im,(0,int((Y1-y)*k)),(8,int((Y1-y)*k)),(0,0,0),1); cv2.putText(im,str(y),(8,int((Y1-y)*k)),0,.4,(0,0,0),1)
cv2.imwrite(sys.argv[1],im)
