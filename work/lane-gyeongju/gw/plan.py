import json,numpy as np,cv2,land,os,sys
s=json.load(open('../../public/dioramas/tours/tour-2723688.json')); o=s['origin']; h=land.Relief(o['lat'],o['lon'],450,hill=True)
x0,x1,y0,y1=map(float,sys.argv[1:5]); K=float(sys.argv[5]); W=int((x1-x0)*K); H=int((y1-y0)*K); im=np.full((H,W,3),255,np.uint8); P=lambda q:np.round(np.c_[(np.asarray(q)[:,0]-x0)*K,(y1-np.asarray(q)[:,1])*K]).astype(np.int32)
X,Y=np.meshgrid(np.linspace(x0,x1,W),np.linspace(y1,y0,H)); Z=h.at(X,Y); st=float(sys.argv[6]) if len(sys.argv)>6 else 5
im[np.abs(np.diff(np.floor(Z/st),axis=0,prepend=0))>0]=(200,225,200); im[np.abs(np.diff(np.floor(Z/st),axis=1,prepend=0))>0]=(200,225,200)
g=10 if K>3 else 50
for v in np.arange(np.ceil(x0/g)*g,x1,g): cv2.line(im,(int((v-x0)*K),0),(int((v-x0)*K),H),(235,235,235) if v%50 else (200,200,255),1); v%50==0 and cv2.putText(im,str(int(v)),(int((v-x0)*K)+2,12),0,.42,(0,0,200),1)
for v in np.arange(np.ceil(y0/g)*g,y1,g): cv2.line(im,(0,int((y1-v)*K)),(W,int((y1-v)*K)),(235,235,235) if v%50 else (200,200,255),1); v%50==0 and cv2.putText(im,str(int(v)),(2,int((y1-v)*K)-2),0,.42,(0,0,200),1)
C=dict(path=(0,120,220),steps=(200,0,200),footway=(200,120,0),track=(90,90,90))
for p in s['paths']:
    q=P(np.array(p['line'],float).reshape(-1,2)*[1,-1]); cv2.polylines(im,[q],False,C.get(p['kind'],(0,0,0)),2); m=q[len(q)//2]; cv2.putText(im,p['osm'][-4:],tuple(int(v) for v in m),0,.4,(0,0,0),1); K>3 and [cv2.circle(im,tuple(int(v) for v in a),2,(0,0,0),-1) for a in q]
for b in s['buildings']: cv2.polylines(im,[P(np.array(b['ring'],float).reshape(-1,2)*[1,-1])],True,(0,0,255),2)
for a in s['areas']: print({k:v for k,v in a.items() if k!='ring'}); 'ring' in a and cv2.polylines(im,[P(np.array(a['ring'],float).reshape(-1,2)*[1,-1])],True,(0,160,0),1)
cv2.imwrite(os.environ['S']+'/gw/plan.png',im)
