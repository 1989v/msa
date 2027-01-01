import io,contextlib,numpy as np
with contextlib.redirect_stdout(io.StringIO()): exec(open('sh_tri.py').read())
from scipy.optimize import least_squares
AA=[(e(-12,0),c(290,553)),(e(-6,0),c(515,553)),(e(6,0),c(975,553)),(e(12,0),c(1207,553)),(e(18,7.4),c(1440,266)),(e(-18,7.4),c(50,262)),(e(-6,7.4),c(517,262)),(e(6,7.4),c(972,264)),(u(-18,14.5),c(80,45)),(u(-6,14.5),c(498,46)),(u(6,14.5),c(912,48)),(u(12,14.5),c(1117,49))]
BB=[(u(-12,14.5),d(640,74)),(u(-6,14.5),d(760,78)),(u(6,14.5),d(993,84)),(u(12,14.5),d(1102,88)),(u(18,14.5),d(1212,91)),(e(-18,7.4),d(527,205)),(e(18,7.4),d(1292,213)),(e(12,7.4),d(1172,212))]
JJ=[(u(-18,14.5),f(988,713)),(u(-12,14.5),f(1040,713)),(u(0,14.5),f(1148,713)),(u(12,14.5),f(1254,714)),(u(18,14.5),f(1310,715)),(e(-18,7.4),f(984,783)),(e(-18,0),f(984,852))]
# unknown points: pillar x,y,ztop ; map x,y of the centre, z
mp=[f(940,985),f(1055,987),f(953,951),f(1050,952)]; off=[(4.65,-4.6),(4.65,4.6),(-4.65,-4.6),(-4.65,4.6)]
def unpack(v): return v[0:6],v[6:12],v[12:18],v[18:21],v[21:24]
def res(v):
    pa,pb,pj,pp,mm=unpack(v); R=[]
    for p,L,W,H in((pa,AA,1600,1067),(pb,BB,1920,1080),(pj,JJ,1800,1200)): R.append((proj(p,np.array([x for x,_ in L],float),W,H)-np.array([q for _,q in L],float)).ravel())
    t=np.array([pp]); R+=[(proj(pa,t,1600,1067)-[[183,305]]).ravel(),(proj(pb,t,1920,1080)-[[1118,358]]).ravel(),(proj(pj,t,1800,1200)-[[804,902]]).ravel()]; t2=t-[0,0,1.58]; R+=[(proj(pa,t2,1600,1067)-[[185,382]]).ravel(),(proj(pb,t2,1920,1080)-[[1118,412]]).ravel()]
    M=np.array([[mm[0]+x,mm[1]+y,mm[2]] for x,y in off]); R.append((proj(pj,M,1800,1200)-np.array(mp)).ravel()*.5); R.append([(mm[2]+.1)*40,(mm[0]-39)*2,(mm[1]-54.5)*2])
    return np.concatenate(R)
best=None
for dj in((169,77,49),(140,70,35),(155,72,42)):
    j0=j.copy(); s=np.array(dj,float); t=np.array([0,63.8,7.]); D=t-s; j0[:3]=s; j0[3]=np.arctan2(D[1],D[0]); j0[4]=-.17; j0[5]=1480
    r=least_squares(res,np.r_[a,b,j0,62,44,6,39,54.5,-.1],loss='soft_l1',f_scale=5,max_nfev=3000)
    if best is None or r.cost<best.cost: best=r
pa,pb,pj,pp,mm=unpack(best.x); r=res(best.x); print('cost',best.cost); [print(n,p[:3].round(2),'yaw',np.degrees(p[3]).round(1),'tilt',np.degrees(p[4]).round(1),'f',p[5].round()) for n,p in(('plaza',pa),('lawn',pb),('air',pj))]; print('pillar',pp.round(2),'map',mm.round(2)); print('res',np.abs(r).round(0).tolist())
out=[job('plaza',pa,(1600,1067),'1:13'),job('lawn',pb,(1920,1080),'1:13'),job('air',pj,(1800,1200),'1:13')]; open('sh_jobs.txt','w').write(' '.join(out)); print(out)
for n,x,y in(('hedge1 w',870,905),('hedge1 e',812,1015),('hedge2 e',745,1110),('lawn e tip',800,1190),('lawn s tip',400,1190),('lawn n',740,960),('bridge nw',880,1180),('bridge w ne',1000,1180),('wall ne',870,1190)): lev(n,(pj,1800,1200),x,y,-1.)
np.save('sh_ba.npy',best.x)
