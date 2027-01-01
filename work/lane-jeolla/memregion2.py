"""writes regions/cheongnam-hall.json: the presidents' hall, its forecourt and the fish pond on one pinned ground. Every corner of the 12 m ground grid is lowered until the ground lies under the modelled sheets"""
import json,os,sys,math,numpy as np
sys.path.insert(0,os.getcwd()); import land,presidents as pr,fishpond as fp
LAT=36.4598906+321.7/110574; k=111320*math.cos(math.radians(LAT)); LON=127.4884904+296.3/k
rel=land.Relief(LAT,LON,560); C=np.array([-375.1,-41.15]); a=math.radians(-114.3); n=np.array([math.cos(a),math.sin(a)]); u=np.array([-n[1],n[0]]); z0=float(rel.at(*C)); FL=-8.3; W0=round(FL-5.0-3.15,2)
R=float(sys.argv[1]); ax=np.linspace(-R,R,int(2*R/12.)+1); N=len(ax); st=ax[1]-ax[0]; X,Y=np.meshgrid(ax,ax,indexing='ij')
loc=lambda X,Y:((X-C[0])*u[0]+(Y-C[1])*u[1],60.8-((X-C[0])*n[0]+(Y-C[1])*n[1]))
def surface(X,Y):
    """height of the modelled sheets, nan where there are none"""
    x,r=loc(X,Y); f=np.full(np.shape(X),np.nan); court=(r>-28.3)&(r<38)&(np.abs(x)<31); f=np.where((r>-32)&(r<-20)&(x>-48)&(x<=-31),FL-5.0,f); niche=(np.abs(x)<6.4)&(r>-1)&(r<16.4); hall=(r>=38)&(r<84)&(np.abs(x)<30); f=np.where(court,FL+pr.lie(np.clip(x,-36,36),np.clip(r,-33,37)),f); f=np.where(niche,FL-5.0,f); f=np.where(hall,FL,f); return np.where(~court&~np.isfinite(f)&fp.zone(X,Y),W0+fp.height(X,Y),f)
m=40; e=(np.arange(m)+.5)/m; q=np.arange(-R,R,1.5); QX,QY=np.meshgrid(q,q,indexing='ij'); F=surface(QX,QY); on=np.isfinite(F); P=np.c_[QX[on],QY[on]]; Fz=F[on]
from scipy.spatial import cKDTree
t=cKDTree(P); d,i=t.query(np.c_[X.ravel(),Y.ravel()]); d=d.reshape(X.shape); near=Fz[i].reshape(X.shape); own=surface(X,Y); G=rel.at(X,Y); w=np.clip((d-3)/26.,0,1); w=w*w*(3-2*w); Z=np.where(np.isfinite(own),own,near)-.30; Z=Z*(1-w)+G*w
ci=np.clip(((P[:,0]+R)/st).astype(int),0,N-2); cj=np.clip(((P[:,1]+R)/st).astype(int),0,N-2); fu=(P[:,0]-ax[ci])/st; fv=(P[:,1]-ax[cj])/st
for it in range(60):
    A,B,D,E=Z[ci,cj],Z[ci+1,cj],Z[ci+1,cj+1],Z[ci,cj+1]; h1=np.where(fu>=fv,A+fu*(B-A)+fv*(D-B),A+fu*(D-E)+fv*(E-A)); h2=A*(1-fu)*(1-fv)+B*fu*(1-fv)+E*(1-fu)*fv+D*fu*fv; v=np.maximum(h1,h2)-(Fz-.14); bad=v>1e-3
    if not bad.any(): break
    L=np.zeros_like(Z)
    for a_,b_,s in((ci,cj,(1-fu)*(1-fv)),(ci+1,cj,fu*(1-fv)),(ci+1,cj+1,fu*fv),(ci,cj+1,(1-fu)*fv)): np.maximum.at(L,(a_[bad],b_[bad]),v[bad]*np.minimum(1,s[bad]*1.6))
    Z=Z-L
print('rounds',it,'left',int(bad.sum()),'worst',float(v.max()))
pin=(d<29); pins=[[round(float(x-C[0]),2),round(float(y-C[1]),2),round(float(z-z0),2)] for x,y,z in zip(X[pin],Y[pin],Z[pin])]
W=lambda x,r:[round(float(v),1) for v in (u*x+n*(60.8-r))]; rel_=lambda p:[round(float(p[0]-C[0]),1),round(float(p[1]-C[1]),1)]
zone=[W(-30,84),W(-31,-28.3),*[rel_(p) for p in((-449,-118),(-449,-203),(-405,-212),(-362,-216),(-331,-213),(-312,-178),(-352,-146))],W(31,-28.3),W(30,84)]
lawn=[W(*p) for p in((-36,-28),(36,-28),(36,40),(34,86),(-34,86),(-36,40))]; wide=fp.RING.copy(); c0=wide.mean(0); wide=c0+(wide-c0)*1.025; wide[:,0]=np.maximum(wide[:,0],-444.8)
lv=min(float((lambda i,j,fu,fv:Z[i,j]*(1-fu)*(1-fv)+Z[i+1,j]*fu*(1-fv)+Z[i,j+1]*(1-fu)*fv+Z[i+1,j+1]*fu*fv)(int((x+R)/st),int((y+R)/st),((x+R)/st)%1,((y+R)/st)%1)) for x,y in wide)
T=[]; rng=np.random.default_rng(8)
for s in(-1,1):   # the wood on the banks beside the hall
    for _ in range(26): x=s*rng.uniform(33,54); r=rng.uniform(-24,74); T.append([*W(x,r),'needleleaved' if rng.random()<.82 else 'broadleaved',round(float(rng.uniform(1.6,2.25)),2)])
for _ in range(400):   # pines on the hill south of the pond and behind the redwoods
    if len(T)>=96: break
    p=np.array([rng.uniform(-446,-366),rng.uniform(-236,-198)]); dd=float(fp.shore(*p))
    if 9<dd<40 and all(np.hypot(*(p-C-np.array(t[:2])))>4.6 for t in T[52:]): T.append([*rel_(p),'needleleaved' if rng.random()<.8 else 'broadleaved',round(float(rng.uniform(1.3,2.0)),2)])
for x,y,kk in((-374,-221,1.6),(-369,-226,1.9),(-379,-226,1.7),(-364,-222,1.5),(-372,-233,2.),(-319,-190,1.),(-326,-203,1.1),(-323,-181,.9)): T.append([*rel_((x,y)),'needleleaved',kk])
lat=LAT+C[1]/110574; lon=LON+C[0]/k; mid=lambda *q:[round(float(v),2) for v in np.array(q)-C]
json.dump({"name":"청남대 대통령기념관과 양어장","origin":{"lat":round(lat,7),"lon":round(lon,7)},"zones":[zone],"only":["-"],"skip":["way/1476683249","way/1476683279","way/1476683281","way/1476683245","way/1476683247"],"style":"gung","soil":False,"face":-114.3,"datum":True,"pins":pins,"lawn":[lawn],"channels":[{"ring":[rel_(p) for p in wide],"depth":.12,"top":round(W0-z0,2)}],"lotus":[[*mid(-420,-150),"nymph"]],"edge":"earth","works":[{"id":"cheongnam-forecourt","name":"대통령기념관 앞뜰","make":"presidents_court","at":[0,0],"turn":-114.3,"args":{},"z":round(FL-z0,2),"keep":4},{"id":"cheongnam-pond","name":"청남대 양어장","make":"cheongnam_pond","at":mid(*fp.O),"turn":-90,"args":{},"z":round(W0-z0,2),"keep":4}],"trees":T},open('regions/cheongnam-hall.json','w'),ensure_ascii=False,indent=1); print(len(pins),'pins z0',round(z0,2),'water',W0,'lv',round(lv,2),'dem road',rel.at(-412,-119),len(T))

gz=lambda x,y:(lambda i,j,u,v:Z[i,j]*(1-u)*(1-v)+Z[i+1,j]*u*(1-v)+Z[i,j+1]*(1-u)*v+Z[i+1,j+1]*u*v)(int((x+R)/st),int((y+R)/st),((x+R)/st)%1,((y+R)/st)%1)
v=np.load(os.path.expanduser('~/.cache/msa-diorama/lane-jeolla/pondcam.npy')); q=(v[0]+math.cos(v[3])*60,v[1]+math.sin(v[3])*60); hp=math.tan(v[4])*60; o=lambda x,y:W0-gz(x,y)
jobs=f'p1={v[0]:.2f},{v[1]:.2f},{v[2]+o(*q):.2f},{q[0]:.2f},{q[1]:.2f},{v[2]+hp+o(*q):.2f}:2 p2=-409,-214,{8.5+o(-402,-165):.1f},-402,-165,{1+o(-402,-165):.1f}:2 walk=-341.7,-160.2,{6.4+o(-353.5,-191.8):.1f},-353.5,-191.8,{5.0+o(-353.5,-191.8):.1f}:2'
open(os.path.expanduser('~/.cache/msa-diorama/lane-jeolla/pondjobs.txt'),'w').write(jobs); print(jobs)
