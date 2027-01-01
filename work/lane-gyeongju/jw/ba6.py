"""all six cameras, the second hall as a rectangle, and the cliff with its top at the published height"""
import sys,os,numpy as np,json; sys.path.insert(0,os.environ['S']+'/jw'); from ba3 import *; import ba2
K=['023','040','002','065','017','064']; TOP=float(os.environ.get('TOP','217')); ALL=ba.O
ALL={k:dict(v) for k,v in O.items()}
P0={'023':[6.4,-42.9,1.5,76.4,17.4,-.3,549],'040':[37.6,-35.1,1.8,79.4,12.3,1.9,467],'002':[-3.7,-48.5,1.5,48,14.3,-.3,1234],'065':[31.9,-39.4,1.5,53.9,11.7,-1,649],'017':[36.1,-30.6,1.5,56.4,9.2,-.4,628],'064':[27,-6,1.5,35,13,0,900]}
FP=['PT','PB','YR','YrR']+G; F=dict(ba2.F); F0={a:F[a] for a in FP}
bs=json.load(open(os.environ['S']+'/jw/ba.json'))['P']
HN=['cx','cy','th','we','de','he','hr','lr','hk','wk','fk','off']; H0=np.array([50.,8.,-163.,7.2,5.2,5.4,8.2,4.,1.3,4.6,2.9,0.]); HS=np.array([8,8,12,1.5,1.2,.8,1.,1.2,.5,.8,.6,.01])
n0=2+len(HN); n=n0+3*len(FP)
def pts(v):
    P=dict(BL=(44.9,-6.1,v[0]),BR=(54.5,-20.,v[0]),BrL=(49.9,-2.75,v[1]),BrR=(59.45,-16.65,v[1])); h=dict(zip(HN,v[2:n0])); t=np.radians(h['th']); f=np.array([np.cos(t),np.sin(t)]); x=np.array([-np.sin(t),np.cos(t)]); c=np.array([h['cx'],h['cy']])   # f: way the front looks; x: local right is at turn+90
    w=lambda a,b,z:(*(c+x*a+f*b),z); P.update(KL=w(-h['we'],h['de'],h['he']),KR=w(h['we'],h['de'],h['he']),KrL=w(-h['lr'],0,h['hr']),KrR=w(h['lr'],0,h['hr']),KcL=w(-h['wk'],h['fk'],h['hk']),KcR=w(h['wk'],h['fk'],h['hk']))
    P.update({a:v[n0+3*i:n0+3+3*i] for i,a in enumerate(FP)}); return P
def R(v):
    P=pts(v); r=[(v[0]-6.45)/.15,(v[1]-10.7)/.2]+list((v[2:n0]-H0)/HS)+[(P[a][j]-F0[a][0][j])/F0[a][1][j]*.5 for a in FP for j in range(3) if a not in G]+[(P['PT'][0]-P['PB'][0])/.1,(P['PT'][1]-P['PB'][1])/.1,(P['Bl'][2]-TOP)/2.]
    az=lambda a:np.array(P[a][:2]); r+=[(np.hypot(*(az(a)-az(b)))-d)/s for a,b,d,s in(('Al','N',18,8),('N','Bl',5,5),('Bl','Br',20,8),('Br','M',12,10),('M','Cr',22,10),('Cr','Dn',25,12),('Dn','Dt',8,8),('Dt','Dr',12,8),('L2r','Al',20,15),('L1','L2l',20,12),('L2l','L2r',22,8))]
    for i,k in enumerate(K):
        p=v[n+7*i:][:7]; W=WH[k]; r+=[(p[2]-1.6)/.3,p[5]*.7]
        if k in SK: r+=list(skyres(p,k)*1.5)
        else: r+=[(p[6]/W[0]-.9)/.4]
        for a,u in ALL[k].items(): r+=list((proj(p,np.array(P[a]),W)-u)/W[0]*(900 if a in G else 300))
    return np.array(r)
if __name__=='__main__':
    o=np.array([20.,-35.,1.6]); s=(TOP-1.6)/(bs['Bl'][2]-1.6); g0={a:(o+(np.array(bs[a])-o)*s if a in G else np.array(bs[a])) for a in FP}
    v=np.r_[6.45,10.7,H0,np.array([g0[a] for a in FP]).ravel(),np.concatenate([P0[k] for k in K])]; xs=np.r_[1,1,HS,np.array([F0[a][1] for a in FP]).ravel(),np.tile([10,10,1,10,10,2,200],len(K))]
    for q in(6,2): r=least_squares(R,v,x_scale=xs,loss='soft_l1',f_scale=q,max_nfev=200); v=r.x
    P=pts(v); print('cost',round(r.cost,1),v[:2].round(2),dict(zip(HN,v[2:n0].round(2).tolist())))
    for a in P: print(a,np.round(P[a],1),'dist',round(float(np.hypot(P[a][0]-20,P[a][1]+35))),'dem',round(float(sky.r.raw(np.array([P[a][0]]),np.array([P[a][1]]))[0]-sky.z0)))
    for i,k in enumerate(K): p=v[n+7*i:][:7]; print(k,p.round(1),'sky rms',round(float(np.sqrt((skyres(p,k)**2).mean())),2) if k in SK else '',{a:tuple((proj(p,np.array(P[a]),WH[k])-u).round().astype(int).tolist()) for a,u in ALL[k].items() if np.abs(proj(p,np.array(P[a]),WH[k])-u).max()>2})
    json.dump(dict(P={a:np.array(q,float).tolist() for a,q in P.items()},hall=dict(zip(HN,v[2:n0].tolist())),cam={k:v[n+7*i:][:7].tolist() for i,k in enumerate(K)},wh=WH),open(os.environ['S']+'/jw/ba.json.new','w'))
