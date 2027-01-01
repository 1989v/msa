"""three cameras and the sizes of the church solved together. x right seen from the front, y back, z up, axis x=0. A front, B east side, C oblique"""
import numpy as np,json; from scipy.optimize import least_squares
from jd_cam import Cam,Q
X0=dict(xa=-.24,ya=-43,za=1.6,wa_=0,pa=.39,ra=0,fa=1980, xb=-38,yb=1,zb=-1,wb_=1.57,pb=.46,rb=0,fb=1270, xc=-19.5,yc3=-44.5,zc3=1.3,wc3=.55,pc=.35,rc=0,fc=2320,
 Wb=8.65,Yb0=-18.2,yf=-19,xf0=8.,xf1=7.3,xg0=5.8,xg1=5.2,Wp=2.8,Yp=-20.6,Wp2=2.9,zp=6.3,wc=2.7,yc=-20.,zc=22.5,Rr=3.,zr=29.5,Rb=2.4,zb0=25,zt=33.4,zx=36.7,
 xs=7.,ys=-16.6,zsx=18.8,zst=17.3,Rs=1.85,zse=14.9,Rs2=1.6,zs2=11.4,zri=17,zce=12.4,wn=4.2,zae=6.6,wa=8.5,zpl=.9,b=4.05,ya0=-15,yc0=-11.5,yre=15.,cyA=1322,cyC=1324,cxC=1920)
N=list(X0); SC=np.array([max(abs(X0[k]),.05) if k not in('xa','wa_','ra','rb','rc') else (1. if k=='xa' else .05) for k in N])
PR=dict(cyA=(1322,60),cyC=(1324,60),cxC=(1920,60),wn=(4.,.3),Wb=(8.65,.12),Yp=(-20.6,.1),za=(1.6,.15),zc3=(1.5,.3),fb=(1275,25),Yb0=(-18.3,.8),yf=(-19.1,.4),yc=(-19.8,.4),zpl=(.9,.15),wa_=(0,.05),ra=(0,.01),rb=(0,.02),rc=(0,.01))
def cams(s): return Cam(s['xa'],s['ya'],s['za'],s['wa_'],s['pa'],s['ra'],s['fa'],1920,s['cyA']),Cam(s['xb'],s['yb'],s['zb'],s['wb_'],s['pb'],s['rb'],s['fb'],960,640),Cam(s['xc'],s['yc3'],s['zc3'],s['wc3'],s['pc'],s['rc'],s['fc'],s['cxC'],s['cyC'])
def obs(s):
    g=s.__getitem__; yT=s['yc']+s['wc']; wc=s['wc']; o=[]   # (name, camera, point, pixel, sigma u, sigma v)
    def pr(n,L,R,w,y,z,sv=2): o.append((n+'L',0,(-w,y,z),Q(*L),2,sv)); o.append((n+'R',0,(w,y,z),Q(*R),2,sv))
    P=lambda n,c,p,q,su=2,sv=2: o.append((n,c,p,q,su,sv))
    for n,x,y,a,c in(('sb',s['Wb'],s['Yb0'],(1155,2296),(1514,2272)),('fb',s['xf0'],s['yf'],(1192,2297),(1603.5,2270)),('fc',s['xf1'],s['yf'],(1257,2299),(1654,2270)),('rb',s['xg1'],s['yf'],(1454,2299),(1824,2268))): P(n+'A',0,(-x,y,0),a); P(n+'C',2,(-x,y,0),c)
    P('gb',0,(-s['xg0'],s['yf'],0),(1398,2297)); P('plA',0,(-s['xf0'],s['yf'],s['zpl']),(1205,2214),50,2); P('plC',2,(-s['xf0'],s['yf'],s['zpl']),(1605,2192),50,2)
    pr('porch',(541,2225),(1083,2224),s['Wp'],s['Yp'],0); P('ppC',2,(-s['Wp'],s['Yp'],0),(2099,2265)); P('pqC',2,(s['Wp'],s['Yp'],0),(2460,2256)); pr('ptop',(555,1612),(1060,1612),s['Wp2'],s['Yp'],s['zp']); P('ptC',2,(s['Wp2'],s['Yp'],s['zp']),(2425,1762))
    pr('corn',(621,556),(981,556),wc,s['yc'],s['zc']); P('cFL',2,(-wc,s['yc'],s['zc']),(2033,666)); P('cFR',2,(wc,s['yc'],s['zc']),(2307,771)); P('cBL',2,(-wc,s['yc']+2*wc,s['zc']),(1864,836)); P('cBn',1,(-wc,s['yc']+2*wc,s['zc']),(1437,478),1.5,1.5); P('cBf',1,(-wc,s['yc'],s['zc']),(1594,480),1.5,1.5)
    pr('rim',(628,352),(966,354),s['Rr'],yT,s['zr']); P('rimB',1,(0,yT+s['Rr'],s['zr']),(1375,388),1.5,15); P('rimF',1,(0,yT-s['Rr'],s['zr']),(1541,375),1.5,15); pr('drum',(655,550),(943,552),s['Rb'],yT,s['zb0'],10)
    for n,p,a,b,c in(('top',(0,yT,s['zt']),(795,178),(1437,286),(2060,287)),('cross',(0,yT,s['zx']),(795,73),(1423,219),(2053,144)),('tfL',(-s['xs'],s['ys'],s['zsx']),(355,897),(1577,503),(1668,907)),('tdL',(-s['xs'],s['ys'],s['zst']),(355,972),(1590,548),(1668,987))): P(n+'A',0,p,Q(*a)); P(n+'B',1,p,b,1.5,1.5); P(n+'C',2,p,c)
    P('tfRA',0,(s['xs'],s['ys'],s['zsx']),Q(1240,890)); P('tfRC',2,(s['xs'],s['ys'],s['zsx']),(2379,1107)); P('tdRA',0,(s['xs'],s['ys'],s['zst']),Q(1243,968)); P('tdRC',2,(s['xs'],s['ys'],s['zst']),(2384,1184))
    pr('te',(220,1113),(1382,1110),s['xs']+s['Rs'],s['ys'],s['zse'],10); pr('ts',(210,1330),(1394,1325),s['xs']+s['Rs2'],s['ys'],s['zs2'],10); P('tsB',1,(-s['xs'],s['ys']-s['Rs2'],s['zs2']),(1701,742),1.5,8)
    x=-s['wa']-.45; z=s['zae']; [P(f'aC{k}',2,(x,s['ya0']+2*k*s['b'],z),q) for k,q in enumerate([(1468.5,1719.6),(1290.7,1806.7),(1168.5,1871.5),(1076,1916),(1005.6,1953)])]; [P(f'aB{k}',1,(x,s['ya0']+2*k*s['b'],z),q,1.5,1.5) for k,q in((1,(1335,914)),(2,(1003,914)))]
    x=-s['wn']-.45; z=s['zce']; [P(f'nC{k}',2,(x,s['yc0']+(k+3)*s['b'],z),q) for k,q in enumerate([(1452.6,1562),(1383,1604.8),(1324.8,1647.4),(1273,1679.6),(1224.8,1709.3)])]; [P(f'nB{k}',1,(x,s['yc0']+k*s['b'],z),q,1.5,1.5) for k,q in((0,(1403.5,742)),(3,(991,742)))]
    P('riC',2,(0,s['yre'],s['zri']),(1377.8,1590)); P('riB',1,(0,s['yre'],s['zri']),(511,660),1.5,1.5); P('riB2',1,(0,s['yre']-20,s['zri']),(1240,661),300,1.5)
    P('plB1',1,(-s['wa']-.1,0,s['zpl']),(1000,1199),300,1.5); P('plB2',1,(-s['wa']-.1,-12,s['zpl']),(1600,1199),300,1.5)
    return o
def res(v,full=False):
    s=dict(zip(N,v*SC)); C=cams(s); O=obs(s); e=[]
    for n,c,p,q,su,sv in O: d=C[c](p)-np.array(q,float); e+=[d[0]/su,d[1]/sv]
    if full: return s,[(n,'ABC'[c],np.round(C[c](p)-np.array(q,float),1)) for n,c,p,q,su,sv in O]
    return np.r_[e,[(s[k]-m)/t for k,(m,t) in PR.items()]]
if __name__=='__main__':
    b=least_squares(res,np.array([X0[k] for k in N])/SC,loss='soft_l1',max_nfev=3000); s,r=res(b.x,True); print(round(b.cost,1)); print({k:round(float(x),2) for k,x in s.items()})
    print('over 4 px:',[(n,c,d.tolist()) for n,c,d in r if np.abs(d).max()>4]); json.dump({k:float(x) for k,x in s.items()},open('jd_sizes3.json','w'))
