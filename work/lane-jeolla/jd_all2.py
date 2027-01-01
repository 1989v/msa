from jd_cam2 import *
import jd_cam2 as J
M=N+'xc yc3 zc3 wc3 pc rc fc'.split(); S2=np.r_[SC,10,-10,1,1,1,.05,1000]; v0=np.r_[best.x,-2,4.5,1.7,.53,.33,0,2.33]
def C_(d): return Cam(d['xc'],d['yc3'],d['zc3'],d['wc3'],d['pc'],d['rc'],d['fc'],1920,1324)
def pts(s):
    yT=s['yc']+s['wc']; wc=s['wc']; a=2*np.pi
    return [('corn FL',(-wc,s['yc'],s['zc']),(2033,666)),('corn FR',(wc,s['yc'],s['zc']),(2307,771)),('corn BL',(-wc,s['yc']+2*wc,s['zc']),(1864,836)),('top',(0,yT,s['zt']),(2060,287)),('cross',(0,yT,s['zx']),(2053,144)),
 ('tfin L',(-s['xs'],s['ys'],s['zsx']),(1668,907)),('tdome L',(-s['xs'],s['ys'],s['zst']),(1668,987)),('tfin R',(s['xs'],s['ys'],s['zsx']),(2379,1107)),('tdome R',(s['xs'],s['ys'],s['zst']),(2384,1184)),
 ('porch L',(-s['Wp'],s['Yp'],0),(2099,2265)),('porch R',(s['Wp'],s['Yp'],0),(2460,2256)),('sbL',(-s['Wb'],s['Yb0'],0),(1514,2272)),('fbL',(-s['xf0'],s['yf'],0),(1603.5,2270)),('fbR',(-s['xf1'],s['yf'],0),(1654,2270)),('rbR',(-s['xg1'],s['yf'],0),(1824,2268)),('ptop L',(-s['Wp2'],s['Yp'],s['zp']),(2068,1737)),('ptop R',(s['Wp2'],s['Yp'],s['zp']),(2425,1762))]
def res3(v,full=False):
    d=dict(zip(M,v*S2)); e=res(v[:len(N)]); C=C_(d); q=[(n,(C(p)-u)/2) for n,p,u in pts(d)]; e3=np.concatenate([x for _,x in q]); r=np.r_[e,e3,(d['zc3']-1.6)/.3]; return (r,d,q) if full else r
b=least_squares(res3,v0,loss='soft_l1',max_nfev=800); r,d,q=res3(b.x,True); print(round(b.cost,1),{k:round(float(x),2) for k,x in d.items()}); print([(n,(x*2).round(0).tolist()) for n,x in q]); e,nm,_=res(b.x[:len(N)],True); print([(n,round(float(x),1)) for n,x in zip(nm,e) if abs(x)>3])
import json; json.dump({k:float(x) for k,x in d.items()},open('jd_sizes2.json','w'))
