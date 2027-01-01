"""writes regions/cheongnam-hall.json: the ground under the presidents' hall pinned to the solved heights"""
import json,os,sys,math,numpy as np
sys.path.insert(0,os.getcwd()); import land,presidents as pr
LAT=36.4598906+321.7/110574; k=111320*math.cos(math.radians(LAT)); LON=127.4884904+296.3/k; R=next(float(r) for r in [560])
import place
rel=land.Relief(LAT,LON,560); C=np.array([-375.1,-41.15]); a=math.radians(-114.3); n=np.array([math.cos(a),math.sin(a)]); u=np.array([-n[1],n[0]]); z0=float(rel.at(*C)); FL=-5.0
R=float(sys.argv[1]); ax=np.linspace(-R,R,int(2*R/12.)+1); P=[]
gx,gr=np.meshgrid(np.arange(-13,13.1,2),np.arange(-13,13.1,2))
def want(x,r):
    if -34<r<38 and abs(x)<31: X=np.clip(x+gx,-36,36); Q=np.clip(r+gr,-33,37); return float(pr.lie(X,Q).min())-.35,0.
    if 36<r<84 and abs(x)<30: return -.35,0.
    X=np.clip(x,-36,36); Q=np.clip(r,-33,84); d=math.hypot(x-X,r-Q); h=float(pr.lie(X,min(Q,37.)))-.6 if r<37 else (-.35 if abs(x)<30 else -.35+.5*min(abs(x)-30,8)); return h,d
for X in ax:
    for Y in ax:
        d=np.array([X,Y])-C; x=float(d@u); r=60.8-float(d@n)
        if abs(x)>66 or not -62<r<112: continue
        h,o=want(x,r); w=float(np.clip(o/24.,0,1)); w=w*w*(3-2*w); g=float(rel.at(X,Y)); P.append([round(float(X-C[0]),2),round(float(Y-C[1]),2),round((FL+h)*(1-w)+g*w-z0,2)])
W=lambda x,r:[round(float(v),1) for v in (u*x+n*(60.8-r))]
zone=[W(*q) for q in((-27,-32),(27,-32),(28,30),(30,84),(-30,84),(-28,30))]
lawn=[W(*q) for q in((-36,-34),(36,-34),(36,40),(34,86),(-34,86),(-36,40))]
T=[]
rng=np.random.default_rng(8)
for s in(-1,1):   # staked pines along the front of the hall and the wood on the banks
    for _ in range(26): x=s*rng.uniform(31,52); r=rng.uniform(-24,74); T.append([*W(x,r),'needleleaved' if rng.random()<.82 else 'broadleaved',round(float(rng.uniform(1.6,2.25)),2)])
lat=LAT+C[1]/110574; lon=LON+C[0]/k
json.dump({"name":"청남대 대통령기념관","origin":{"lat":round(lat,7),"lon":round(lon,7)},"zones":[zone],"only":["-"],"style":"gung","soil":False,"face":-114.3,"datum":True,"pins":P,"lawn":[lawn],"works":[{"id":"cheongnam-forecourt","name":"대통령기념관 앞뜰","make":"presidents_court","at":[0,0],"turn":-114.3,"args":{},"z":round(FL-z0,2),"keep":4}],"trees":T},open('regions/cheongnam-hall.json','w'),ensure_ascii=False,indent=1); print(len(P),'pins',z0,FL-z0)
