# cameras of wm2/c, d, r in the frame of wm_cam.py, with the canopy, the dome and the end pavilions as unknowns
from wm_cam import *
V=np.load('~/.cache/msa-diorama/lane-seoul/wm_cam.npy'); P0,C0=unpack(V)
t=np.radians(2.2); X_=np.array([np.cos(t),np.sin(t)]); Y_=np.array([-np.sin(t),np.cos(t)]); O_=np.array([-114.5,-85.])
loc=lambda p:np.array([(np.array(p)-O_)@X_,(np.array(p)-O_)@Y_]); glob=lambda q:O_+X_*q[0]+Y_*q[1]
WL,WR=loc((-180.4,-190.4)),loc((-169.,-190.2)); EL,ER=loc((-47.,-187.7)),loc((-36.6,-187.4))
U=dict(p=6.,yD=35.,zA=41.,zb=20.,zs=15.5,zw=-.4,zt=11.,zm=2.9,mp=12.,a=3.,wa=13.4,ha=24.4,zl=22.9,t1=10.9,t2=19.9,ht=31.,cb=11.5,zn=14.,zf=4.6,zmid=16.5,m0=43.,m1=55.)
k2=list(U)
def q2(u): return dict(Atl=(-u['wa'],-u['a'],u['ha']),Atr=(u['wa'],-u['a'],u['ha']),Wtr=(P0['wW'],11.5,P0['hW']),logo=(0.07,-u['a'],u['zl']),T1=(u['t1'],u['mp'],u['ht']),T2=(u['t2'],u['mp'],u['ht']),apex=(0.1,u['yD'],u['zA']),
 cl=(-u['cb'],-u['p'],u['zb']),cr=(u['cb'],-u['p'],u['zb']),sail=(0,-u['p'],u['zs']),Ofr=(P0['wO'],0,P0['hF']),
 wl0=(*WL,u['zw']),wr0=(*WR,u['zw']),wlt=(*WL,u['zt']),wrt=(*WR,u['zt']),wlm=(*WL,u['zm']),wrm=(*WR,u['zm']),el0=(*EL,u['zw']),er0=(*ER,u['zw']),elt=(*EL,u['zt']),ert=(*ER,u['zt']),elm=(*EL,u['zm']),erm=(*ER,u['zm']))
EN=loc((-50.4,-82.4)); ED=(EN-EL)/np.linalg.norm(EN-EL)
# points on the inner face of the east colonnade whose place along it is free: (photo, pixel, which height, which place, first guess)
S2=[('r',(500,400),'zt',None,14),('r',(300,460),'zt',None,26),('r',(170,505),'zt',None,40),('r',(530,790),'zm',None,12),('r',(330,470),'zmid',None,45),('r',(20,450),'zmid','m1',0),
    ('c',(1810,672),'zt','m0',0),('c',(1900,670),'zt',None,35),('c',(1155,668),'zn',None,100),('c',(1400,655),'zn',None,78),('c',(1570,645),'zn',None,60),('c',(1810,638),'zmid','m0',0),('c',(1592,642),'zmid','m1',0),('c',(1230,757),'zf',None,98),('c',(1400,757),'zf',None,78)]
S2=[s for s in S2 if s[1]!=(330,470)]; FS=[i for i,s in enumerate(S2) if s[3] is None]
W2={'c':(1920,1405),'d':(1920,1440),'r':(1920,1440)}
O2={'c':dict(Atl=(417,463),logo=(611,508),Wtr=(1142,583),T1=(703,452),T2=(785,464),apex=(345,362),cl=(540,528),cr=(797,560)),
 'd':dict(Atl=(960,620),logo=(1113,646),Wtr=(1607,688),T1=(1187,593),T2=(1263,598),cl=(1060,672),cr=(1282,686),wl0=(246,1085),wr0=(967,1050),wlt=(304,178),wrt=(949,288),wlm=(262,850),wrm=(968,853)),
 'r':dict(el0=(832,935),er0=(1124,921),elt=(832,303),ert=(1121,400),elm=(832,768),erm=(1128,775)),
 'o':dict(apex=co(1010,60),cl=co(585,508),cr=co(1445,508),sail=co(1012,672),Atl=co(515,345),Atr=co(1502,342),logo=co(1012,410),T1=co(1372,200),T2=co(1676,200))}
s0={'c':[-75,-135,1.6,np.radians(40),.1,0,np.log(1500)],'d':[-75,-128,1.6,np.radians(10),.1,0,np.log(1500)],'r':[45,-128,1.6,np.radians(25),.1,0,np.log(1500)]}
ns=list(s0)
nv=len(k2)+7*len(ns)
def un2(v): return dict(zip(k2,v)),{n:v[len(k2)+7*i:len(k2)+7*i+7] for i,n in enumerate(ns)}
def res2(v):
    u,c=un2(v); q=q2(u); c=dict(c,o=C0['o']); wh=dict(W2,o=W['o']); out=[]
    for n in O2:
        k=list(O2[n]); d=(proj(c[n],[q[a] for a in k],wh[n])-np.array([O2[n][a] for a in k])); out.append(d.ravel()/4)
        if n!='o': out.append([(c[n][2]-1.7)/.4,c[n][5]/.02,(np.exp(c[n][6])/W2[n][0]-.8)/.2])
    for i,(n,px,h,pl,g) in enumerate(S2):
        a=u[pl] if pl else v[nv+FS.index(i)]; out.append((proj(c[n],[(*(EL+ED*a),u[h])],wh[n])[0]-px)/4)
    out.append([max(0,c['c'][1]+131)/.5,(u['zf']-4.6)/.3]); out.append([(u['mp']-10)/6,(u['a']-3)/3,(u['p']-7)/5,(u['yD']-38)/15,(u['zw']+.4)/.2]); return np.concatenate(out)
if __name__=='__main__':
    best=None
    for dx in(-15,0,15):
        for dy in(-12,0,12):
            s1={n:[a[0]+dx,a[1]+dy,*a[2:]] for n,a in s0.items()}
            s=least_squares(res2,np.r_[list(U.values()),*[s1[n] for n in ns],[S2[i][4] for i in FS]],loss='soft_l1',x_scale='jac',max_nfev=2000)
            if best is None or s.cost<best.cost: best=s
    u,c=un2(best.x); print('cost',best.cost,{k:round(float(a),2) for k,a in u.items()}); print('ends',WL.round(1),WR.round(1),EL.round(1),ER.round(1))
    for n in ns:
        k=list(O2[n]); q=q2(u); d=proj(c[n],[q[a] for a in k],W2[n])-np.array([O2[n][a] for a in k]); print(n,np.round(c[n][:6],3),'map',glob(c[n][:2]).round(1),'f',round(float(np.exp(c[n][6])))); print('   ',{a:tuple(np.round(b).astype(int).tolist()) for a,b in zip(k,d)})
    np.save('wm_cam2.npy',best.x)
