import sys,os; sys.path.insert(0,os.environ['S']+'/ss'); import numpy as np, cv2, json; import cam; from cam import proj,back,P; from scipy.optimize import least_squares
S=os.environ['S']+'/ss/'; T=json.load(open('../../public/dioramas/tours/tour-1115613.json')); W={l['osm'][4:]:np.array(l['line']).reshape(-1,2)*[1,-1] for l in T['paths']}; LK=np.array(next(a['ring'] for a in T['areas'] if a['kind']=='water')).reshape(-1,2)*[1,-1]
f=lambda u,v:((1500+u)/3,(1700+v)/3)
def near(a,b): return [k for k,q in W.items() if np.hypot(*(q-a).T).min()<3 and np.hypot(*(q-b).T).min()<3]
print('south road',near((-126,-151),(1,-153)) or [ (k,q.round().tolist()) for k,q in W.items() if np.hypot(*(q-[1,-153]).T).min()<6][:4]); 
RD,LN=W['1473312118'],np.array([[-132,-211],[0,-209.]]); dens=lambda q:np.concatenate([np.linspace(a,b,30) for a,b in zip(q[:-1],q[1:])])
ON=[(RD,3.,[(640,1010),(720,900),(880,650),(950,560)]),(LN,4.,[(1115,800),(1170,700),(1205,620)]),(LK,0.,[(668,778),(628,832),(1140,278)])]
Q=P+[((180,-224,4.),f(1597,214)),((162,-283,5.),f(1762,252)),((0,-209,4.),f(1222,585))]
X=np.array([a for a,b in Q],float); Y=np.array([b for a,b in Q],float)
def res(p):
    r=[(proj(p,X)-Y).ravel()]
    for q,z,uv in ON:
        q=dens(q) if len(q)<20 else dens(np.r_[q[-16:],q[:1]]); U=proj(p,np.c_[q,np.full(len(q),z)]); a,b=U[:-1],U[1:]
        for w in uv:
            w=np.array(f(*w)); t=np.clip(((w-a)*(b-a)).sum(1)/(((b-a)**2).sum(1)+1e-9),0,1); d=np.hypot(*(a+(b-a)*t[:,None]-w).T); r.append([d.min()])
    return np.concatenate([np.ravel(v) for v in r])
best=None
for y0 in(30,40,50):
    for h in(300,430): r=least_squares(res,[-500,-380,h,np.radians(y0),-.4,800],loss='soft_l1',f_scale=4); best=r if best is None or r.cost<best.cost else best
p=best.x; print('cam',p[:3].round(1),'yaw',np.degrees(p[3]).round(1),'pitch',np.degrees(p[4]).round(1),'f',p[5].round()); R=res(p); print(R[:len(X)*2].reshape(-1,2).round(1).tolist()); print(R[len(X)*2:].round(1)); np.save(S+'cam3.npy',p)
a=cv2.imread(S+'p/25.jpg'); k=3; a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
def line(q,z,c,w=2):
    X=np.c_[dens(np.array(q).reshape(-1,2)*[1,-1]),np.full((len(q)//2-1)*30,z)]; y,t=p[3],p[4]; F=np.array([np.cos(y)*np.cos(t),np.sin(y)*np.cos(t),np.sin(t)]); ok=(X-p[:3])@F>20; u=proj(p,X)
    for i in range(len(u)-1):
        if ok[i] and ok[i+1]: cv2.line(a,tuple(int(v*k) for v in u[i]),tuple(int(v*k) for v in u[i+1]),c,w)
for r in T['areas']: line(r['ring'],0,(255,200,0) if r['kind']=='water' else (200,200,200) if r['kind']=='parking' else (0,160,0))
for r in T['paths']: line(r['line'],2,(0,120,255) if r['kind'] in('footway','path') else (0,255,255))
for r in T['buildings']: line(r['ring'],3,(0,0,255))
cv2.imwrite(S+'over1.jpg',a[1300:2880,1000:3640]); 
