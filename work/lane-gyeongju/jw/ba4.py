import sys,os,numpy as np,json; sys.path.insert(0,os.environ['S']+'/jw'); from ba3 import *; import ba2
FN=ba2.FN; F=dict(ba2.F); K=['023','040','002','065','017']
P0={'023':[7.4,-43.1,1.7,76.8,17.4,-.7,556],'040':[37.6,-35,1.5,78.5,12.5,1.8,500],'002':[-.1,-44.8,1.5,48.6,13.7,1.2,1121],'065':[31.3,-40.4,1.5,54.2,12.5,-.7,666],'017':[36.6,-29.1,1.5,55.2,9.4,.1,589]}
n=2+3*len(FN)
def pts(v): P=dict(BL=(44.9,-6.1,v[0]),BR=(54.5,-20.,v[0]),BrL=(49.9,-2.75,v[1]),BrR=(59.45,-16.65,v[1])); P.update({a:v[2+3*i:5+3*i] for i,a in enumerate(FN)}); return P
def R(v,skyon=True):
    P=pts(v); r=[(v[0]-6.35)/.15,(v[1]-10.6)/.2]+[(v[2+3*i+j]-F[a][0][j])/F[a][1][j]*.7 for i,a in enumerate(FN) for j in range(3)]+[(P['PT'][0]-P['PB'][0])/.1,(P['PT'][1]-P['PB'][1])/.1]
    for i,k in enumerate(K):
        p=v[n+7*i:][:7]; W=WH[k]; r+=[(p[2]-1.6)/.4,p[5]*.7]+list(skyres(p,k)*1.5)
        for a,u in O[k].items(): r+=list((proj(p,np.array(P[a]),W)-u)/W[0]*(900 if a in G else 250))
    return np.array(r)
v=np.r_[6.35,10.6,np.array([F[a][0] for a in FN]).ravel(),np.concatenate([P0[k] for k in K])]
xs=np.r_[1,1,np.array([F[a][1] for a in FN]).ravel(),np.tile([10,10,1,10,10,2,200],len(K))]
for s in(5,2): r=least_squares(R,v,x_scale=xs,loss='soft_l1',f_scale=s,max_nfev=300); v=r.x
P=pts(v); J=r.jac; C=np.linalg.pinv(J.T@J); sd=np.sqrt(np.diag(C)); print('cost',round(r.cost,1),v[:2].round(2))
for i,a in enumerate(FN): print(a,np.round(P[a],1),'+-',sd[2+3*i:5+3*i].round(1),'dist',round(float(np.hypot(P[a][0]-20,P[a][1]+35))),'dem',round(float(sky.r.raw(np.array([P[a][0]]),np.array([P[a][1]]))[0]-sky.z0)))
for i,k in enumerate(K): p=v[n+7*i:][:7]; print(k,p.round(1),'sky rms',round(float(np.sqrt((skyres(p,k)**2).mean())),2),{a:tuple((proj(p,np.array(P[a]),WH[k])-u).round().astype(int).tolist()) for a,u in O[k].items() if np.abs(proj(p,np.array(P[a]),WH[k])-u).max()>2})
json.dump(dict(P={a:np.array(q,float).tolist() for a,q in P.items()},cam={k:v[n+7*i:][:7].tolist() for i,k in enumerate(K)},wh=WH),open(os.environ['S']+'/jw/ba.json','w'))
