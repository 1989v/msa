"""cameras of the front photo (f2) and of the east side photo (j9), solved together with the sizes both show. x right seen from the front, y back, z up, axis x=0"""
import numpy as np; from scipy.optimize import least_squares
np.set_printoptions(suppress=True,linewidth=160,precision=2)
Q=lambda u,v:(u*1.0166+1113,v*1.0166+52)
class Cam:
    def __init__(s,X,Y,Z,yaw,pit,rol,f,cx,cy):
        s.o=np.array([X,Y,Z]); s.f,s.cx,s.cy=f,cx,cy; cyw,sy,cp,sp=np.cos(yaw),np.sin(yaw),np.cos(pit),np.sin(pit)
        fw=np.array([sy*cp,cyw*cp,sp]); r=np.array([cyw,-sy,0]); u=np.cross(r,fw); s.r=r*np.cos(rol)+u*np.sin(rol); s.u=u*np.cos(rol)-r*np.sin(rol); s.fw=fw
    def __call__(s,P): d=np.array(P,float)-s.o; w=d@s.fw; return np.stack([s.cx+s.f*(d@s.r)/w,s.cy-s.f*(d@s.u)/w],-1)
    def ray(s,u,v): d=s.fw+s.r*(u-s.cx)/s.f-s.u*(v-s.cy)/s.f; return s.o,d
    def on(s,u,v,axis,val): o,d=s.ray(u,v); return o+d*(val-o[axis])/d[axis]
N='xa ya za wa_ pa ra fa xb yb zb wb_ pb rb Wb Yb0 Wp Yp Wp2 zp w1 z1 w2 z2 yt wc yc zc Rr zr Rb zb0 zt zx xs ys zsx zst Rs zse Rs2 zs2 zri zce wn zae wa zpl yf xf0 xf1 xg0 xg1'.split()
X0=dict(xa=0,ya=-42,za=1.6,wa_=0,pa=.33,ra=0,fa=3300,xb=-28,yb=-3,zb=1.6,wb_=1.57,pb=.25,rb=0,Wb=8.7,Yb0=-19.5,Wp=2.75,Yp=-20.75,Wp2=2.7,zp=7,w1=2.8,z1=13,w2=2.4,z2=18,yt=-19.3,wc=2.5,yc=-19.1,zc=21,Rr=2.4,zr=25,Rb=2.1,zb0=21.5,zt=28,zx=31,xs=6.6,ys=-17.4,zsx=18,zst=17,Rs=1.6,zse=14.5,Rs2=1.6,zs2=11.5,zri=14,zce=11.5,wn=3.6,zae=7.5,wa=7.9,zpl=1.0,yf=-19.4,xf0=8.3,xf1=7.6,xg0=6.05,xg1=5.4)
SC=np.array([max(abs(X0[k]),.05) if k not in('xa','wa_','ra','rb') else 1. for k in N]); SC[N.index('wa_')]=.1; SC[N.index('ra')]=.05; SC[N.index('rb')]=.05
def cams(s): return Cam(s['xa'],s['ya'],s['za'],s['wa_'],s['pa'],s['ra'],s['fa'],1920,1322),Cam(s['xb'],s['yb'],s['zb'],s['wb_'],s['pb'],s['rb'],1263.2,960,640)
def terms(s):
    A,B=cams(s); a=[];b=[]; yT=s['yc']+s['wc']
    def pair(L,R,w,y,z,n): a.append((n+'L',(-w,y,z),Q(*L)));a.append((n+'R',(w,y,z),Q(*R)))
    a+=[('sbL',(-s['Wb'],s['Yb0'],0),(1155,2296)),('fbL',(-s['xf0'],s['yf'],0),(1192,2297)),('fbR',(-s['xf1'],s['yf'],0),(1257,2299)),('rbL',(-s['xg0'],s['yf'],0),(1398,2297)),('rbR',(-s['xg1'],s['yf'],0),(1454,2299))]; pair((541,2225),(1083,2224),s['Wp'],s['Yp'],0,'porch'); pair((555,1612),(1060,1612),s['Wp2'],s['Yp'],s['zp'],'porchtop')
    pair((572,1082),(1035,1082),s['w1'],s['yt'],s['z1'],'sh1'); pair((602,780),(998,783),s['w2'],s['yt'],s['z2'],'sh2'); pair((621,556),(981,556),s['wc'],s['yc'],s['zc'],'cornice')
    pair((628,352),(966,354),s['Rr'],yT,s['zr'],'rim'); pair((655,550),(943,552),s['Rb'],yT,s['zb0'],'drum'); a+=[('top',(0,yT,s['zt']),Q(795,178)),('cross',(0,yT,s['zx']),Q(795,73))]
    pair((355,897),(1240,890),s['xs'],s['ys'],s['zsx'],'tfin'); pair((355,972),(1243,968),s['xs'],s['ys'],s['zst'],'tdome'); pair((220,1113),(1382,1110),s['xs']+s['Rs'],s['ys'],s['zse'],'teave'); pair((210,1330),(1394,1325),s['xs']+s['Rs2'],s['ys'],s['zs2'],'tstring')
    b+=[('cornN',(-s['wc'],s['yc']+2*s['wc'],s['zc']),(1437,478)),('cornF',(-s['wc'],s['yc'],s['zc']),(1594,480)),('rimB',(0,yT+s['Rr'],s['zr']),(1375,388)),('rimF',(0,yT-s['Rr'],s['zr']),(1541,375)),('topB',(0,yT,s['zt']),(1437,286)),('crossB',(0,yT,s['zx']),(1423,219)),
        ('tfinB',(-s['xs'],s['ys'],s['zsx']),(1577,503)),('tdomeB',(-s['xs'],s['ys'],s['zst']),(1590,548)),('teaveB',(-s['xs'],s['ys']+s['Rs'],s['zse']),(1538,648)),('teaveF',(-s['xs'],s['ys']-s['Rs'],s['zse']),(1677,626)),('tstrF',(-s['xs'],s['ys']-s['Rs2'],s['zs2']),(1701,742))]
    c=[(0,s['zri'],1000,661),(0,s['zri'],1400,661.5),(-s['wn']-.45,s['zce'],1000,744),(-s['wn']-.45,s['zce'],1500,745),(-s['wa']-.4,s['zae'],1150,916),(-s['wa']-.4,s['zae'],1600,916),(-s['wa'],s['zpl'],1360,1199),(-s['wa'],s['zpl'],1700,1199)]
    return A,B,a,b,c
PR=dict(yf=(-19.4,.4),Wb=(8.65,.15),Yb0=(-18.8,.8),Wp=(2.8,.15),Yp=(-20.75,.12),yt=(-19.3,.3),wa=(7.85,.2),za=(1.6,.15),zb=(0,1.5),yc=(-19.1,.3),wn=(3.8,.8),zpl=(1.,.25),zb0=(21.8,1.5))
def res(v,full=False):
    s=dict(zip(N,v*SC)); A,B,a,b,c=terms(s); e=[]; names=[]
    for n,P,q in a: d=(A(P)-q)/2.; e+=list(d); names+=[n+'u',n+'v']
    for n,P,q in b: d=(B(P)-q)*np.array([1,.1 if n in('teaveB','rimB','teaveF','rimF') else 1]); e+=list(d); names+=[n+'u',n+'v']
    for x,z,u,vv in c: p=B.on(u,vv,0,x); e.append((p[2]-z)*40); names.append('line')
    e+=[(s[k]-m)/t for k,(m,t) in PR.items()]; return (np.array(e),names,s) if full else np.array(e)
best=None
for xb in(-24,-30,-36):
    for ya in(-36,-44,-52):
        x=dict(X0,xb=xb,ya=ya,fa=3300*(-ya-19)/24); r=least_squares(res,np.array([x[k] for k in N])/SC,loss='soft_l1',max_nfev=600)
        if best is None or r.cost<best.cost: best=r
e,names,s=res(best.x,True)
if __name__=='__main__':
    print(round(best.cost,1),{k:round(float(v),2) for k,v in s.items()}); print([(n,round(float(x),1)) for n,x in zip(names,e) if abs(x)>3]); print('rms',round(float(np.sqrt((e[:len(names)]**2).mean())),2))
A,B=cams(s)
