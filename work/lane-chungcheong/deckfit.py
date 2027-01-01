from castna import *; import glasshouse as G
from scipy.optimize import least_squares
w=G.petal('NW'); s=np.arange(w.N+1)*w.len/w.N; t=np.linspace(-1,1,61)
def out(p):
    a,b,dep,pw,e0=p[:5]; q=a+(b-a)*(t+1)/2; B=np.stack([np.interp(q,s,w.E[:,i]-w.out[:,i]*.3) for i in(0,1)],1); o=np.stack([np.interp(q,s,w.out[:,i]) for i in(0,1)],1); return B+o*(dep*(1-np.abs(t)**pw)+e0)[:,None],B
P=lambda v,F,z:proj(C[v],np.c_[F+O,np.full(len(F),z)],V[v]['wh'])
def res(p):
    F,B=out(p); zf,zt=p[5:7]; r=[]
    for z,yl,ye,ym,yr,yL in((zt,224,219.4,151.3,155,164.5),(zf,236,230.6,158.8,163,169)):
        c=P('c',F,z); i=c[:,0].argmin(); r+=[c[i,0]-44.5,(c[i,1]-yl)*.5,*(c[-1]-[98.1,ye])]
        d=P('d',F,z); j=np.argsort(d[:,0]); r+=[(np.interp(255,d[j,0],d[j,1])-ym)*2,d[-1,0]-323.8,(d[-1,1]-yr),d[:,0].min()-181,(d[0,1]-yL)*.5]
    i=np.hypot(*(F-[-72,24]).T).argmin(); r+=[np.hypot(*(F[i]-[-72,24]))*2,(p[3]-2.2)*.3,(p[4]-1)*.3]; return np.array(r)
if __name__=='__main__':
    f=least_squares(res,[78,102,5,2.2,1.,18.5,19.8],bounds=([65,96,1,1.2,0,16,17],[90,112,12,5,4,21,22])); print(f.x.round(2)); print(f.fun.round(1)); F,B=out(f.x); print(F[::10].round(1).tolist())
    for z,lab in((f.x[5]-1.5,''),(f.x[6]+1.35,'rail')): print(lab,P('d',F,z)[30].round(1),P('c',F,z)[-1].round(1))
    for v,pts in(('c',[(20+385/8,185+565/8),(20+600/8,185+445/8)]),('d',[(255,90+(1008-680)/4),(200,90+(1020-680)/4),(315,90+(1000-680)/4),(255,90+(895-680)/4)])):
        for q in pts: print(v,np.round(q,1),wall(v,*q,'NW'))
