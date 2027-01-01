import sys,os; sys.path[:0]=['.']
import json,numpy as np,cv2,land
s=json.load(open('../../public/dioramas/tours/tour-2723688.json')); o=s['origin']; c=land.Cover('tour-2723688',o['lat'],o['lon'])
K=1.2; n=int(900*K); ax=(np.arange(n)+.5)/K-450; X,Y=np.meshgrid(ax,ax[::-1]); im=np.full((n,n,3),255,np.uint8)
for k,col in dict(grass=(120,220,230),tree=(90,140,60),crop=(180,180,255),bare=(160,160,160),built=(60,60,220),water=(220,120,60)).items(): im[c.at(k,X,Y)>.5]=col
P=lambda q:np.round(np.c_[(np.asarray(q)[:,0]+450)*K,(450-np.asarray(q)[:,1])*K]).astype(np.int32)
for p in s['paths']: cv2.polylines(im,[P(np.array(p['line'],float).reshape(-1,2)*[1,-1])],False,(0,0,200),1)
for b in s['buildings']: cv2.polylines(im,[P(np.array(b['ring'],float).reshape(-1,2)*[1,-1])],True,(0,0,0),2)
h=land.Relief(o['lat'],o['lon'],450,hill=True); Z=h.at(X,Y); im[np.abs(np.diff(np.floor(Z/20),axis=0,prepend=0))>0]//=2
for v in range(-400,401,100): cv2.putText(im,str(v),(int((v+450)*K),12),0,.45,(0,0,0),1); cv2.putText(im,str(v),(2,int((450-v)*K)),0,.45,(0,0,0),1); im[:,int((v+450)*K)]//=2; im[int((450-v)*K)]//=2
cv2.imwrite(os.environ['S']+'/gw/cov.png',im); print(Z.min(),Z.max())
