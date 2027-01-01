"""look at a clear satellite picture of the marsh from above, with a grid in site metres: s2.py find | s2.py <scene> <out.png> [half width m]"""
import sys,json,urllib.request as U,numpy as np
LA,LO=35.550715,128.415104; API='https://earth-search.aws.element84.com/v1/search'
def call(b): return json.load(U.urlopen(U.Request(API,json.dumps(b).encode(),{'Content-Type':'application/json','User-Agent':'diorama-survey'}),timeout=60))
if sys.argv[1]=='find':
    for y in(2022,2023,2024,2025):
        r=call(dict(collections=['sentinel-2-l2a'],intersects=dict(type='Point',coordinates=[LO,LA]),datetime=f'{y}-01-01T00:00:00Z/{y}-12-31T23:59:59Z',limit=60,query={'eo:cloud_cover':{'lt':6}}))
        for f in sorted(r['features'],key=lambda f:f['properties']['datetime']): print(f['id'],f['properties']['datetime'][:10],round(f['properties']['eo:cloud_cover'],1))
else:
    import rasterio,cv2; from rasterio.warp import transform; from rasterio.windows import from_bounds
    i,o=sys.argv[1:3]; h=float(sys.argv[3]) if len(sys.argv)>3 else 1100
    f=json.load(U.urlopen(U.Request(f'https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/{i}',headers={'User-Agent':'diorama-survey'}),timeout=60)); u=f['assets']['visual']['href']; k=np.cos(np.radians(LA)); d=111320.
    with rasterio.open(u) as s:
        n=int(2*h/2.5); X,Y=np.meshgrid(np.linspace(-h,h,n),np.linspace(h,-h,n)); ex,ey=transform('EPSG:4326',s.crs,(LO+X/(d*k)).ravel(),(LA+Y/110950.).ravel()); ex,ey=np.array(ex),np.array(ey); w=from_bounds(ex.min()-20,ey.min()-20,ex.max()+20,ey.max()+20,s.transform); A=s.read([3,2,1],window=w); t=~s.window_transform(w); c,r=t*(ex,ey)
    P=np.stack([cv2.remap(A[j].astype(np.float32),(c-.5).reshape(n,n).astype(np.float32),(r-.5).reshape(n,n).astype(np.float32),cv2.INTER_CUBIC) for j in range(3)],2); lo,hi=np.percentile(P,(1,99.5)); P=np.clip((P-lo)/(hi-lo),0,1)**.8*255; S=1800/n; P=cv2.resize(P,(1800,1800),interpolation=cv2.INTER_CUBIC).clip(0,255).astype(np.uint8)
    for v in range(-int(h//100)*100,int(h)+1,100):
        q=int((v+h)/(2*h)*1800); m=v%500==0
        for a,b in(((q,0),(q,1800)),((0,1800-q),(1800,1800-q))): L=P.copy(); cv2.line(L,a,b,(0,255,255) if m else (255,255,255),1); P=cv2.addWeighted(L,.6 if m else .25,P,.4 if m else .75,0)
        cv2.putText(P,str(v),(q+2,12),0,.4,(0,255,255),1); cv2.putText(P,str(v),(2,1800-q-2),0,.4,(0,255,255),1)
    cv2.imwrite(o,P)
