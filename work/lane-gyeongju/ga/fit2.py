import os,json,sys; exec(open(os.environ['S']+'/ga/fit.py').read().split("fit('d00'")[0])
import landmarks as L
r=json.load(open('regions/gwangalli.json')); w={x['id']:x for x in r['works']}
hz={}
for k in('gw-twin-1','gw-twin-2','gw-turret'):
    x=w[k]; s=L.MAKE[x['make']](**x['args'])[0]; z=max(m.v and max(p[:,2].max() for p in m.v) or 0 for m in s.m.values()); hz[k]=z+x['z']; print(k,round(hz[k],1),x['z'])
A=np.array([-27.98,663.64]); B_=np.array([-16.87,625.34]); P=lambda q,z:np.array([*q,z]); T=np.array([-6.2,563.3])
def go(name,W,H,pts,starts,z):
    best=None; P_=np.array([a for a,_ in pts]); q=np.array([b for _,b in pts],float); ok=~np.isnan(q)
    for e in starts:
        for f0 in(900,1800,3500):
            fun=lambda v:np.r_[(np.nan_to_num(cam(np.r_[v[0],v[1],z,v[2:]],P_,W,H)-q))[ok],0]
            try: s=least_squares(fun,[*e,ya(e,A),0,f0],x_scale=[50,50,.1,.1,300],loss='soft_l1',f_scale=6)
            except Exception: continue
            if best is None or s.cost<best.cost: best=s
    v=best.x; yaw,pit,f=v[2:]; e=np.array([v[0],v[1],z]); t=e+400*np.array([np.cos(yaw)*np.cos(pit),np.sin(yaw)*np.cos(pit),np.sin(pit)]); print(name,'eye',np.round(e,1),'target',np.round(t,1),'fov',round(float(np.degrees(2*np.arctan(H/2/f))),2),'err',np.round(cam(np.r_[e,v[2:]],P_,W,H)-q).tolist())
n=np.nan; z1,z2=hz['gw-twin-1'],hz['gw-twin-2']
go('k1',1800,510,[(P(A,z1),(1130,66)),(P(B_,z2),(1337,78)),(P(A,3),(1130,457)),(P(T-[0,3],3),(1708,460)),(P((-18.16,594.21),3),(1482,455))],[(-300,600),(-400,650),(-350,500),(-600,560)],4.5)
go('k4',1500,1547,[(P(A,z1),(317,109)),(P(B_,z2),(735,247)),(P(A,3),(317,1205)),(P(B_,3),(735,1185)),(P(T-[0,5],3),(1431,1170))],[(-150,740),(-180,700),(-120,720),(-200,640)],4.2)
s=open(os.environ['S']+'/ga/fit.py').read(); exec(s[s.index("def fixed("):s.index("for e in((-35")]); print('---')
K4=[(P(A,z1),(317,109)),(P(B_,z2),(735,247)),(P(A,3),(317,1205)),(P(B_,3),(735,1185)),(P(T-[0,5],3),(1431,1170))]
for e in((-180,740,4.2),(-165,760,4.2),(-195,700,4.2),(-210,760,4.2),(-150,770,4.2)): fixed('k4',1500,1547,K4,e)
K1=[(P(A,z1),(1130,66)),(P(B_,z2),(1337,78)),(P(A,3),(1130,457)),(P(B_,3),(1337,457)),(P(T-[0,3],3),(1708,460)),(P((-18.16,594.21),3),(1482,455))]
for e in((-469,351,4.5),(-700,330,4.5),(-800,150,4.5),(-600,480,4.5)): fixed('k1',1800,510,K1,e)
