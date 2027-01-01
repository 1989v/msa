import io,contextlib,numpy as np
with contextlib.redirect_stdout(io.StringIO()): exec(open('sh_ba.py').read().split('best=None')[0])
# camera of the lawn picture alone: points of the building, and the four sheep that all stand one height tall
s=lambda X,Y:((150+X/4)*1920/995,(370+(Y-725)/4)*1920/995)
T=dict(LB=(s(330,775),s(330,945)),LF=(s(290,925),s(290,1155)),RB=(s(1160,740),s(1160,888)),RF=(s(1285,947),s(1285,1218)))
def res(v,full=False):
    R=[(proj(v[:6],np.array([x for x,_ in BB],float),1920,1080)-np.array([q for _,q in BB],float)).ravel()]
    for i,(k,(t,b)) in enumerate(T.items()):
        X=v[6+3*i:9+3*i]; R+=[(proj(v[:6],X[None],1920,1080)-np.array([b])).ravel(),(proj(v[:6],(X+[0,0,v[18]])[None],1920,1080)-np.array([t])).ravel(),[(X[2]-float(np.interp(X[0],[4,49.4,75,90],[0,-1.23,-1.75,-2.3])))/.15*3]]
    return np.concatenate(R) if not full else R
for h0,x0 in((.85,92),(.6,84),(1.,98)):
    v=np.r_[x0,38,-.5,np.radians(170),np.radians(4),2000, 69,36.7,-1.6, 74,37,-1.7, 66,40,-1.5, 75,39.5,-1.75, h0]; r=least_squares(res,v,loss='soft_l1',f_scale=4,max_nfev=8000); v=r.x
    print('cost',round(r.cost,1),v[:3].round(2),np.degrees(v[3:5]).round(1),'f',v[5].round(),'sheep h',v[18].round(2),[v[6+3*i:9+3*i].round(1).tolist() for i in range(4)])
for hh in(.75,.85,.95):
    f=lambda w:res(np.r_[w,hh]); r=least_squares(f,v[:18],loss='soft_l1',f_scale=4,max_nfev=8000); w=r.x; print('h',hh,'cost',round(r.cost,1),w[:3].round(2),np.degrees(w[3:5]).round(1),'f',w[5].round(),[w[6+3*i:9+3*i].round(1).tolist() for i in range(4)]); print(job('lawn',w[:6],(1920,1080),'1:HH'))
print('--- eye east fixed')
SP=dict(RB=(66.1,40.3),LB=(68.9,36.65),LF=(74.15,37.15),RF=(75.45,39.45)); zz=lambda x:float(np.interp(x,[4,49.4,75,90],[0,-1.23,-1.75,-2.3]))
for x0 in(85,88,91):
    def f(w):
        v=np.r_[x0,w]; R=[(proj(v,np.array([x for x,_ in BB],float),1920,1080)-np.array([q for _,q in BB],float)).ravel()]
        for k,p in SP.items(): R.append((proj(v,np.array([[*p,zz(p[0])]]),1920,1080)-np.array([T[k][1]])).ravel()*.25)
        return np.concatenate(R)
    r=least_squares(f,[38,-.6,np.radians(170),np.radians(4.5),1900],loss='soft_l1',f_scale=6,max_nfev=5000); v=np.r_[x0,r.x]; e=f(r.x); print(x0,'cost',round(r.cost,1),v[1:3].round(2),'f',v[5].round(),'building err',np.abs(e[:16]).round().astype(int).tolist(),'sheep err px',(e[16:]*4).round().astype(int).tolist()); print(job('lawn',v,(1920,1080),'1:HH'))
