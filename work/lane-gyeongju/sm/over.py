import json,os,numpy as np,cv2
S=os.environ['S']+'/sm/'; d=json.load(open(os.environ['LANE_ROOT']+'/portal-fe/public/dioramas/tours/tour-132532.json')); a=cv2.imread(S+'w2/051.img'); a=cv2.resize(a,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC)
src=np.float32([(-57,90.3),(34.3,96.4),(-50.5,18.6),(37.8,25.8)]); dst=np.float32([(502,330),(961,331),(505,684),(973,682)])*4/3; M=cv2.getPerspectiveTransform(src,dst)
P=lambda r:np.round(cv2.perspectiveTransform(np.float32(np.c_[r[::2],-np.asarray(r[1::2])])[None],M)[0]).astype(np.int32)
for b in d['buildings']:
    q=P(b['ring'])
    if (q[:,0]<-50).all() or (q[:,0]>2050).all() or (q[:,1]<-50).all() or (q[:,1]>1330).all(): continue
    cv2.polylines(a,[q],True,(255,0,255) if b['kind']=='roof' else (0,0,255),2); c=q.mean(0).astype(int); cv2.putText(a,b['osm'][-5:],(int(c[0])-28,int(c[1])),0,.6,(0,0,0),4); cv2.putText(a,b['osm'][-5:],(int(c[0])-28,int(c[1])),0,.6,(255,255,255),1)
cv2.imwrite(S+'over.jpg',a,[1,90]); print(M.tolist()); I=np.linalg.inv(M); f=lambda *p:cv2.perspectiveTransform(np.float32([[[x*4/3,y*4/3] for x,y in p]]),I)[0].round(1).tolist()
print('station',f((1390,310),(1485,310),(1485,550),(1390,550))); print('north arcade end',f((1355,340),(210,332)),'south',f((1330,675),(0,682)))
