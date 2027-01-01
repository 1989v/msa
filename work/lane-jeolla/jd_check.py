from jd_cam import *
yT=s['yc']+s['wc']; wc=s['wc']
P=[('corn FL',(-wc,s['yc'],s['zc']),(2033,666)),('corn FR',(wc,s['yc'],s['zc']),(2307,771)),('corn BL',(-wc,s['yc']+2*wc,s['zc']),(1864,836)),('top',(0,yT,s['zt']),(2060,287)),('cross',(0,yT,s['zx']),(2053,144)),
 ('tfin L',(-s['xs'],s['ys'],s['zsx']),(1668,907)),('tdome L',(-s['xs'],s['ys'],s['zst']),(1668,987)),('tfin R',(s['xs'],s['ys'],s['zsx']),(2379,1107)),('tdome R',(s['xs'],s['ys'],s['zst']),(2384,1184)),
 ('porch L',(-s['Wp'],s['Yp'],0),(2068,2263)),('porch R',(s['Wp'],s['Yp'],0),(2460,2256)),('base L',(-s['Wb'],s['Yb0'],0),(1603,2277)),('base R',(s['Wb'],s['Yb0'],0),(2632,2247))]
def r3(v): C=Cam(v[0]*10,v[1]*10,1.7,v[2],v[3],v[4],v[5]*1000,1920,1324); return np.concatenate([C(p)-q for _,p,q in P])
b3=min((least_squares(r3,[x,-4,w,.35,0,2.1],loss='soft_l1') for x in(-1,-2) for w in(.3,.5,.7)),key=lambda r:r.cost); v=b3.x; print('camera',v*[10,10,1,1,1,1000]); e3=r3(v).reshape(-1,2)
for (n,_,_),d in zip(P,e3): print(n,d.round(1),end='; ')
print('\nmean',np.hypot(*e3.T).mean().round(1),'max',np.hypot(*e3.T).max().round(1),'px of 3840')
C3=Cam(v[0]*10,v[1]*10,1.7,v[2],v[3],v[4],v[5]*1000,1920,1324)
