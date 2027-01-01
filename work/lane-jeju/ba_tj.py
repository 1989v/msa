import numpy as np
from scipy.optimize import least_squares
# points: start (x,y,z), sigma of the map prior on x,y and on z
P=dict(Ttop=((270,35,77.5),(2,2,1.)),Tbase=((270,35,46),(2,2,20)),statue=((200,4,62),(20,20,30)),archtop=((230,0,55),(6,6,30)),archfoot=((230,3,48),(6,6,30)),archtip=((222,-10,45),(10,10,30)),Mb=((220,-60,18),(60,60,30)),Mt=((220,-60,21),(60,60,30)),stack=((215,-40,35),(60,60,40)),F=((281,26,48),(3,3,30)),K=((286,24,45),(5,5,30)),sSW=((290,23,40),(3,3,30)),sNE=((306,45,40),(3,3,30)),sSE=((297.5,25,40),(3,3,30)),N=((237,-64,0),(6,6,.5)),R=((299,-41,0),(7,7,.5)),cape=((375,56,0),(6,6,.5)),bldW=((237,41,60),(2.5,8,30)))
C=dict(B4=(1920,1440,1442,[250,-195,3,-.1,.2],{'Ttop':(1227,703),'statue':(900,752),'archtop':(985,766),'Mb':(770,930),'Mt':(770,893),'F':(1299,872),'K':(1325,887),'sSW':(1380,932),'sSE':(1478,938),'N':(915,1168),'R':(1485,1172),'cape':(1845,1178),'bldW':(1030,775)}),
 B7=(1920,1440,1497,[258,28,58,4.0,-.1],{'archtop':(1310,445),'archfoot':(1440,640),'archtip':(1205,735),'statue':(1630,395),'Mb':(637,973),'Mt':(637,885),'stack':(970,710)}),
 r=(1920,1434,1600,[258,28,56,4.0,-.1],{'archtop':(1215,104),'archfoot':(1410,335),'archtip':(1105,520),'statue':(1602,85),'Mb':(207,1200),'Mt':(205,1065),'stack':(695,808)}),
 C5=(1920,2560,2071,[235,8,50,1.2,0.],{'Ttop':(625,191),'Tbase':(633,1296),'F':(1023,1545),'K':(1145,1643),'sSW':(1573,1944),'sNE':(1209,1724)}),
 e=(1920,1283,1300,[255,-30,26,.4,.3],{'Ttop':(722,45),'Tbase':(692,500),'F':(942,650),'K':(1015,700),'sSE':(1400,905)}),
 C4=(1920,1440,1553,[200,70,85,2.,-.2],{'Ttop':(1345,395),'Tbase':(1307,1050)}))
HZ=dict(B4=[(1900,1162)],B7=[(0,487),(1130,520)],r=[(0,677),(900,662)],C5=[(1504,1253)],e=[(1700,1175)],C4=[(0,283),(1920,297)])
pn=list(P); cn=list(C)
def cam(q): x,y,z,a,b,c,f=q; F=np.array([np.sin(a)*np.cos(b),np.cos(a)*np.cos(b),np.sin(b)]); R=np.array([np.cos(a),-np.sin(a),0]); U=np.cross(R,F); return np.array([x,y,z]),R*np.cos(c)+U*np.sin(c),U*np.cos(c)-R*np.sin(c),F,f
def proj(q,p,W,H,inf=False):
    o,R,U,F,f=cam(q); d=np.asarray(p,float) if inf else np.asarray(p)-o; w=d@F; w=max(w,.1) if w>0 else -max(-w,.1); return np.array([W/2+f*(d@R)/w,H/2-f*(d@U)/w])
def res(v,full=False):
    X=v[:3*len(pn)].reshape(-1,3); Q=v[3*len(pn):].reshape(-1,7); o=[]
    for i,k in enumerate(pn): o+=list((X[i]-P[k][0])/P[k][1])
    o+=[(X[pn.index('Ttop')]-X[pn.index('Tbase')])[j]/.2 for j in(0,1)]+[(X[pn.index('Mt')]-X[pn.index('Mb')])[j]/.3 for j in(0,1)]
    for z in('sNE','sSE'): o.append((X[pn.index('sSW')][2]-X[pn.index(z)][2])/.4)
    for j,k in enumerate(cn):
        W,H,f0,s,ob=C[k]; q=Q[j]; o+=[(q[6]/f0-1)/(.03 if k!='r' and k!='e' else .15),q[5]/.05]
        for n,(a,b) in ob.items(): e=proj(q,X[pn.index(n)],W,H)-(a,b); o+=list(np.clip(e/6,-300,300))
        for a,b in HZ[k]:   # the row of the horizon in this column
            _,R,U,F,f=cam(q); d=F*f+R*(a-W/2)+U*(H/2-b); o.append(d[2]/np.linalg.norm(d)*f/4)
    if 1: o.append((Q[cn.index('B4')][2]-3)/1.5)
    return np.array(o)
def run():
    best=None; g=np.random.default_rng(0)
    for t in range(int(__import__('os').environ.get('N','6'))):
        v=np.r_[np.concatenate([np.array(P[k][0],float) for k in pn]),np.concatenate([np.r_[C[k][3],0,C[k][2]] for k in cn])]
        if t: v+=np.r_[g.normal(size=3*len(pn))*np.repeat([1,1,1],1).tolist()*len(pn)*3 if 0 else g.normal(size=3*len(pn))*4,np.tile([12,12,3,.15,.05,.01,20],len(cn))*g.normal(size=7*len(cn))]
        r=least_squares(res,v,loss='soft_l1',max_nfev=120)
        if best is None or r.cost<best.cost: best=r
    return best
if __name__=='__main__':
    b=run(); X=b.x[:3*len(pn)].reshape(-1,3); Q=b.x[3*len(pn):].reshape(-1,7); print('cost',round(b.cost,1))
    for k,x in zip(pn,X): print(k,x.round(1))
    for k,q in zip(cn,Q): print(k,q.round(3),{n:(proj(q,X[pn.index(n)],C[k][0],C[k][1])-ob).round().tolist() for n,ob in C[k][4].items()})
    np.save(__file__.replace('ba_tj.py','tj_cams.npy'),dict(X={k:x for k,x in zip(pn,X)},Q={k:q for k,q in zip(cn,Q)}),allow_pickle=True)
