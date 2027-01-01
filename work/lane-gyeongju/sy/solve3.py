# the lookout tower: width, depth, overhang, lean and heights from corners read by eye; total height 20.5 m is published
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
N=['W','D','P','Hb','p','lean','lat','st','sb','ut','ub','vt','vb','zq']; g0=[4.5,5,2.5,17.5,2.8,-2.5,0,19.3,18.5,13.8,13.,14.4,13.6,17.6]; H=20.5
def pt(k,g):
    d=dict(zip(N,g)); e,z=k.split('@'); z={'H':H,'0':0.}.get(z) if z in('H','0') else d['zq']-d['p']*int(z[1:]) if z[0]=='q' else d[z]
    x0=0 if e[0]=='F' else d['D'] if e[0]=='B' else -d['P']; y=0 if e[1]=='0' else d['W']; z+=-d['lean']/H*x0*(k.split('@')[1][0]=='q'); return np.array([x0+d['lean']*z/H,y+d['lat']*z/H,z])
V=dict(
 b178=((900,1200),{'P0@H':(107,108),'B0@H':(555,108),'P0@Hb':(130,275),'F0@Hb':(288,278),'P1@Hb':(157,456),'F1@Hb':(303,457),'B0@st':(571,170),'B0@sb':(582,215),'B0@ut':(637,440),'B0@ub':(652,493),'P0@q0':(130,265),'F0@q0':(288,250),'B0@q0':(578,222),'F0@q1':(313,428),'B0@q1':(625,390),'F0@q2':(345,614),'B0@q2':(670,571),'F0@q3':(382,815),'B0@q3':(722,768)},(6,-28,1),(-1,0,13)),
 b072=((1024,576),{'P0@H':(643,149),'B0@H':(738,157),'B1@H':(791,155),'P0@Hb':(645,206),'F0@Hb':(677,211),'B0@st':(740,182),'B0@sb':(740,196),'B0@ut':(747,278),'B0@ub':(748,293),'B1@vt':(793,257),'B1@vb':(794,271),'F0@q0':(677,205),'B0@q0':(742,202),'F0@q2':(680,313),'B0@q2':(748,318),'B1@q2':(795,308),'F0@q3':(683,366),'B0@q3':(750,376),'B1@q3':(796,363),'F0@q4':(687,423),'B0@q4':(752,432),'B1@q4':(798,414)},(25,-30,26),(0,8,11)),
 s121=((1500,1001),{'P1@H':(1030,519),'B1@H':(942,511),'P1@Hb':(1020,587),'F1@Hb':(991,583),'B1@vt':(932,618),'B1@vb':(931,633),'B1@q0':(941,556),'F1@q1':(983,640),'F1@q2':(977,700),'F1@q3':(970,760),'F1@q4':(963,818),'F0@q1':(1057,635),'F0@q2':(1050,694),'F0@q3':(1040,751),'B1@q2':(927,665),'B1@q3':(920,728),'B1@q4':(914,785)},(-30,40,22),(0,5,16)),
 b069=((1024,576),{'P1@H':(477,287),'P0@H':(516,295),'B0@H':(550,281),'B1@H':(514,274),'P1@Hb':(480,318),'P0@Hb':(517,326),'F1@Hb':(493,321),'F0@0':(538,449),'B0@0':(558,437),'B0@ut':(552,339),'B0@ub':(553,346)},(-60,-60,60),(0,0,10)))
def look(c,t):
    c,t=np.array(c,float),np.array(t,float); f=t-c; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); return np.stack([r,np.cross(f,r),f]),c
x0=list(g0)
for k,v in V.items(): M,c=look(v[2],v[3]); x0+=[np.log(max(v[0])*.75),*c,*R.from_matrix(M).as_rotvec()]
def res(x,full=False):
    g=x[:14]; i=14; out=[]; pr={}
    for k,v in V.items():
        f=np.exp(x[i]); c=x[i+1:i+4]; M=R.from_rotvec(x[i+4:i+7]).as_matrix(); i+=7; w=1000/max(v[0])
        for n,q in v[1].items(): X=M@(pt(n,g)-c); d=max(X[2],1); a=(f*X[0]/d+v[0][0]/2-q[0],f*X[1]/d+v[0][1]/2-q[1]); ww=w*(.3 if n.endswith('@0') else 1); out+=[a[0]*ww,a[1]*ww]; pr[k,n]=np.round(a,1)
    return pr if full else np.array(out+[(x[6])*1.5])
best=None
for it in range(24):
    r=np.random.default_rng(it); y=np.array(x0); y[14:]+=r.normal(0,1,len(y)-14)*np.tile([.25,9,9,6,.12,.12,.12],4)*(it>0)
    try: s=least_squares(res,y,loss='soft_l1',max_nfev=200)
    except Exception: continue
    if best is None or s.cost<best.cost-.05: best=s; print(it,round(s.cost,1),dict(zip(N,s.x[:14].round(2))))
x=best.x; i=14
for k in V: print(k,'f',round(np.exp(x[i])),'cam',x[i+1:i+4].round(1)); i+=7
print({k:tuple(v) for k,v in res(x,True).items() if max(abs(v))>4})
