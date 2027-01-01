import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); import dem,numpy as np,land,cv2
sid,out=sys.argv[1:3]; W=float(sys.argv[3]) if len(sys.argv)>3 else None; cx,cy=(float(sys.argv[4]),float(sys.argv[5])) if len(sys.argv)>5 else (0,0); st=float(sys.argv[6]) if len(sys.argv)>6 else 10
s,d,x=dem.place(sid); R=float(d['radius']); rel=land.Relief(d['origin']['lat'],d['origin']['lon'],R,hill=True); W=W or R+60; N=1500; k=N/(2*W)
im=np.full((N,N,3),255,np.uint8); ax=(np.arange(N)+.5)/k-W; X,Y=np.meshgrid(ax+cx,-ax+cy); Z=rel.raw(X,Y); t=np.clip((Z-Z.min())/(np.ptp(Z)+1e-6),0,1); im[:]=np.stack([235-60*t,245-50*t,255-90*t],-1)
b=np.floor(Z/st); e=(b!=np.roll(b,1,0))|(b!=np.roll(b,1,1)); im[e]=(150,150,150); b5=np.floor(Z/(5*st)); e=(b5!=np.roll(b5,1,0))|(b5!=np.roll(b5,1,1)); im[e]=(60,60,60)
P=lambda q:np.round(np.c_[(np.asarray(q,float)[:,0]-cx+W)*k,(W-np.asarray(q,float)[:,1]+cy)*k]).astype(np.int32)
def line(q,c,w=1,cl=False): cv2.polylines(im,[P(q)],cl,c,w,cv2.LINE_AA)
def text(p,s,c=(0,0,0),z=.36): cv2.putText(im,s,tuple(int(v) for v in P([p])[0]),cv2.FONT_HERSHEY_SIMPLEX,z,c,1,cv2.LINE_AA)
for l in x['lines']: line(l['line'],dict(coastline=(255,0,0),cliff=(0,0,255),river=(200,200,0),stream=(200,200,0),wall=(20,60,120)).get(l['kind'],(120,120,120)),2); text(np.array(l['line'])[len(l['line'])//2],l['kind'][:5]+l['osm'][-4:],(120,0,0))
for l in d['paths']: line(land.ring(l['line']),(0,140,255)); text(land.ring(l['line'])[len(l['line'])//4],l['kind'][:4]+l['osm'][-4:],(0,90,200),.32)
for a in x['areas']: line(a['ring'],(200,0,200),1,True); text(a['ring'][0],a['kind']+a['osm'][-4:],(160,0,160))
for a in d['areas']: q=land.ring(a['ring']); line(q,(0,150,0) if a['kind']!='water' else (255,80,0),1,True); text(q[0],a['kind']+a['osm'][-4:],(0,110,0))
for a in d['buildings']: q=land.ring(a['ring']); line(q,(0,0,0),1,True); text(q[0],a['osm'][-4:],(0,0,0),.3)
for p in x['points']: cv2.circle(im,tuple(int(v) for v in P([p['p']])[0]),4,(0,0,255),-1); text(p['p'],p['osm'][-5:] if 'osm' in p else '?',(0,0,200))
g=100 if W>300 else 50 if W>120 else 20
for v in np.arange(np.ceil((cx-W)/g)*g,cx+W,g): p=int((v-cx+W)*k); im[:,p]=im[:,p]*.8; cv2.putText(im,f'{v:.0f}',(p+2,10),0,.36,(0,0,0),1)
for v in np.arange(np.ceil((cy-W)/g)*g,cy+W,g): p=min(int((W-v+cy)*k),len(im)-1); im[p]=im[p]*.8; cv2.putText(im,f'{v:.0f}',(2,p-2),0,.36,(0,0,0),1)
for v in range(int(Z.min()//(5*st))*int(5*st),int(Z.max()),int(5*st)):
    yy,xx=np.nonzero(np.abs(Z-v)<st*.04+.02); 
    if len(xx): i=len(xx)//3; cv2.putText(im,str(v),(int(xx[i]),int(yy[i])),0,.4,(0,0,0),1)
cv2.imwrite(out,im); print([(p['name'],[round(v) for v in p['p']]) for p in x['points']])
