# contours and map lines round the garden, north up, 1 px = 1.2 m
import os,json,cv2,numpy as np,sys; sys.path.insert(0,'.'); import land
S=os.environ['S']+'/sy/'; hz=land.Relief(36.092154,128.680049,2000.); K=1.2; X0,Y1=-700,1750; W,H=int(2300/K),int(2450/K)
x=X0+np.arange(W)*K; y=Y1-np.arange(H)*K; X,Y=np.meshgrid(x,y); Z=hz.raw(X,Y); Z=cv2.GaussianBlur(Z.astype(np.float32),(0,0),12); print(Z.min(),Z.max())
im=np.full((H,W,3),255,np.uint8); c=np.floor(Z/10); e=(c!=np.roll(c,1,0))|(c!=np.roll(c,1,1)); im[e]=(190,190,190); c=np.floor(Z/50); e=(c!=np.roll(c,1,0))|(c!=np.roll(c,1,1)); im[e]=(90,90,200)
p=lambda q:np.round([[(a-X0)/K,(Y1-b)/K] for a,b in q]).astype(np.int32)
for i,w in json.load(open(S+'osm.json')).items():
    q=p(w['q']); col={'water':(220,120,0),'track':(60,140,60),'building':(0,0,0)}.get(w['k'],(0,0,220)); 
    if w['k']=='water': cv2.fillPoly(im,[q],(250,220,180))
    cv2.polylines(im,[q],False,col,2,16); a=q[len(q)//2]; cv2.putText(im,(w['k'][:5]+' '+i[-5:]),(int(a[0]),int(a[1])),0,.45,col,1,16)
for a in range(-600,1600,200): cv2.putText(im,str(a),(int((a-X0)/K),12),0,.5,(0,0,0),1); cv2.line(im,(int((a-X0)/K),0),(int((a-X0)/K),H),(235,235,235),1)
for b in range(-600,1800,200): cv2.putText(im,str(b),(2,int((Y1-b)/K)),0,.5,(0,0,0),1); cv2.line(im,(0,int((Y1-b)/K)),(W,int((Y1-b)/K)),(235,235,235),1)
cv2.imwrite(S+'plot.png',im)
