import sys,json,cv2,numpy as np; sys.path.insert(0,'.'); import land
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
D=sys.argv[1]
rel=land.Relief(35.438805,127.828698,450,[],hill=True); H=lambda p:np.array([float(rel.at(a,b)) for a,b in p])
R=json.load(open(D+'/osm.json')); road=np.array(next(p for i,t,p in R if i.endswith('1077418014')),float)
def dens(p,s=2.):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; q=np.arange(0,d[-1],s); return np.stack([np.interp(q,d,p[:,k]) for k in(0,1)],1)
Q=dens(road); m=(Q[:,1]<-20)&(Q[:,1]>-262)&(Q[:,0]>-330); Q=Q[m]; Q3=np.c_[Q,H(Q)]
px=np.array([(0,527),(50,525),(150,505),(250,468),(330,430),(420,385),(460,345),(490,300),(510,250),(525,210),(545,170),(580,130),(640,95),(720,60),(800,38),(880,30),(980,38),(1050,55),(1100,75),(1150,100),(1200,125),(1250,150),(1300,170),(1350,185),(1400,205),(1450,225),(1500,245),(1550,262),(1600,285),(1700,310),(1800,345)],float); px=dens(px,8.)
# parallel halls: a (hall centre on the ground), g (gate centre); eave and ridge lengths
def proj(c,P):
    x,y,z,yaw,pit,f,cu,cv=c[:8]; f=f*1000; d=np.asarray(P,float)-np.array([x,y,z]); cy,sy=np.cos(yaw),np.sin(yaw); cp,sp=np.cos(pit),np.sin(pit)
    fw=np.array([cy*cp,sy*cp,-sp]); rt=np.array([sy,-cy,0]); up=np.cross(rt,fw); w=d@fw; w=np.where(w>1,w,1)
    return np.stack([cu*1000+f*(d@rt)/w,cv*1000-f*(d@up)/w],1)
TREE=None
def res(c,f0,wf):
    p=proj(c,Q3); a=cKDTree(p).query(px)[0]
    # gate width 15.2 m seen as 76 px at (873,82); hall upper eave seen 252 px; the line hall-gate runs along the yaw
    x,y,z,yaw=c[:4]; n=np.array([np.cos(yaw),np.sin(yaw)]); u=np.array([-n[1],n[0]])
    h=np.array([c[8],c[9]]); g=h+n*c[10]+u*1.6
    E=[(*(h+u*(s*13.6)-n*11),71.3) for s in(1,-1)]+[(*(h+u*(s*8.9)),76.6) for s in(1,-1)]+[(*(g+u*(s*7.6)-n*2.9),62.9) for s in(1,-1)]
    T=np.array([(746,303),(998,302),(790,208),(943,208),(835,81),(911,81)],float)
    return np.r_[np.minimum(a,200),(proj(c,E)-T).ravel()*1.5,(c[5]-f0)*wf]
best=[]
for f0,wf in((.774,0),(1.0,500),(1.28,500),(1.6,500)):
    b=None
    for x0,z0 in((-296,129),(-330,150),(-370,190)):
        try: r=least_squares(res,[x0,-177,z0,.25,.75,f0,.89,.32,-229,-153,58],args=(f0,wf),loss='soft_l1',f_scale=6,x_scale=[30,30,30,.2,.2,.3,.1,.3,5,5,5],max_nfev=600)
        except Exception as e: print(e); continue
        if b is None or r.cost<b.cost: b=r
    c=b.x; print('f0',f0,'cost',round(b.cost,1),'cam',c[:3].round(1),'yaw',np.degrees(c[3]).round(1),'pitch',np.degrees(c[4]).round(1),'f',c[5].round(3),'cu,cv',c[6:8].round(3),'hall',c[8:10].round(1),'L',c[10].round(1)); rr=res(c,f0,wf); print('  hall/gate residuals',(rr[-13:-1]/1.5).round(1),'road mean',np.abs(rr[:-13]).mean().round(1)); best.append(c.tolist())
json.dump(best,open(D+'/cam2.json','w'))
