"""palcam3.py : 온실을 빼고 정자(pav)의 축과 문의 축을 따로 미지수로 두어 푼다. 온실 어긋남은 정원 방향각의 오차로 읽는다"""
import palcam as q,palcam2 as w,numpy as np; from scipy.optimize import least_squares
def res(v):
    c,a,pv,sh=v[:6],v[6],v[7],v[8]; e=[]
    for X,p in(((14.3,-5+sh,0),(1530,499)),((14.3,-5+sh,2.62),(1530,383)),((14.3,-11+sh,0),(1797,507)),((14.3,-11+sh,2.62),(1797,392)),((12.5,-9.,.1),(1700,512))): d=q.proj(c,X)[0]-p; e+=[*(d if len(e)<8 else [0,d[1]*2])]
    for y,t,b in((a-4.1,(858,700),(805,945)),(a+4.1,(108,640),(112,890))): e+=[*(q.proj(c,(-19.9,y,2.69))[0]-t)*.6,*(q.proj(c,(-19.9,y,.55))[0]-b)*.6]
    i=q.proj(c,q.RIM); e+=[(i[:,0].min()-950)*3,(i[:,0].max()-1305)*3,(i[:,1].max()-628)*3]
    n=q.proj(c,[(-12.5,y,.1) for y in np.linspace(-9,9,37)]); o=np.argsort(n[:,0]); e+=[(np.interp(u,n[o,0],n[o,1])-z)*3 for u,z in((940,766),(1430,812))]
    n=q.proj(c,[(12.5,y,.1) for y in np.linspace(-12,13,37)]); o=np.argsort(n[:,0]); e+=[(np.interp(u,n[o,0],n[o,1])-z)*3 for u,z in((790,474),(1030,487))]
    for y,u in((pv+4.3,1045),(pv-4.3,1475)): e+=[q.proj(c,(14.9,y,3.6))[0][0]-u]
    e+=[sh*6]
    return np.array(e)
b=min((least_squares(res,[x,y,z,yw,-.15,f,2.5,2.5,0],loss='soft_l1',f_scale=10) for x in(-30,-36) for y in(-7,0) for z in(6,8) for yw in(.3,.15) for f in(1700,2100)),key=lambda r:r.cost); c=b.x; print(c.round(3),round(b.cost,1)); print(res(c).round(0))
for k in w.CL: print(k,q.proj(c[:6],w.CL[k]).min(0).round(),q.proj(c[:6],w.CL[k]).max(0).round())
