"""part of a satellite picture with a 50 m grid in site metres, to read shore lines by eye: zoom.py <scene> <out> x0 y0 x1 y1"""
import sys,json,urllib.request as U,numpy as np,rasterio,cv2; from rasterio.warp import transform; from rasterio.windows import from_bounds
LA,LO=35.550715,128.415104; i,o=sys.argv[1:3]; x0,y0,x1,y1=map(float,sys.argv[3:7]); W=1700; H=int(W*(y1-y0)/(x1-x0)); k=np.cos(np.radians(LA)); d=111320.
f=json.load(U.urlopen(U.Request(f'https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/{i}',headers={'User-Agent':'diorama-survey'}),timeout=60)); u=f['assets']['visual']['href']
with rasterio.open(u) as s:
    X,Y=np.meshgrid(np.linspace(x0,x1,W),np.linspace(y1,y0,H)); ex,ey=transform('EPSG:4326',s.crs,(LO+X/(d*k)).ravel(),(LA+Y/110574.).ravel()); ex,ey=np.array(ex),np.array(ey); w=from_bounds(ex.min()-30,ey.min()-30,ex.max()+30,ey.max()+30,s.transform); A=s.read([3,2,1],window=w); t=~s.window_transform(w); c,r=t*(ex,ey)
P=np.stack([cv2.remap(A[j].astype(np.float32),(c-.5).reshape(H,W).astype(np.float32),(r-.5).reshape(H,W).astype(np.float32),cv2.INTER_CUBIC) for j in range(3)],2); lo,hi=np.percentile(P,(1,98.5)); P=(np.clip((P-lo)/(hi-lo),0,1)**.75*255).astype(np.uint8); q=W/(x1-x0)
for v in range(int(np.ceil(x0/50))*50,int(x1)+1,50): L=P.copy(); m=v%100==0; a=int((v-x0)*q); cv2.line(L,(a,0),(a,H),(0,255,255) if m else (255,255,255),1); P=cv2.addWeighted(L,.55 if m else .25,P,.45 if m else .75,0); m and cv2.putText(P,str(v),(a+2,12),0,.45,(0,255,255),1)
for v in range(int(np.ceil(y0/50))*50,int(y1)+1,50): L=P.copy(); m=v%100==0; a=int((y1-v)*q); cv2.line(L,(0,a),(W,a),(0,255,255) if m else (255,255,255),1); P=cv2.addWeighted(L,.55 if m else .25,P,.45 if m else .75,0); m and cv2.putText(P,str(v),(2,a-2),0,.45,(0,255,255),1)
cv2.imwrite(o,P)
