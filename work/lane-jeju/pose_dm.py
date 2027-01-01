import numpy as np
from scipy.optimize import least_squares
f=dict(e4=818,c14=665.6,c15=665.6,c1=665.6,d10=818,c8=1785,d9=818,a3=646,a4=904,a5=990)
# photo: {point: (x px, height px or None)}
M=dict(e4=dict(B=(493,109),K=(537,None),D=(843,110)),c14=dict(B=(360,100),K=(455,None),D=(718,95),T=(876,None)),c15=dict(G=(235,208),K=(512,None),B=(815,111)),c1=dict(B=(375,145),D=(572,317)),
 d10=dict(G=(360,105),T=(255,None),B=(456,63)),c8=dict(P=(290,187),B=(405,245),D=(597,187),T=(612,None)),d9=dict(P=(740,220)),a3=dict(G=(480,173),Q=(369,95),R=(636,None)),a4=dict(G=(700,245),Q=(545,140),R=(930,None)),a5=dict(G=(340,322),Q=(876,None)))
CP=dict(e4=(89,119,5),c14=(85,97,15),c15=(72,80,15),c1=(66,68,12),d10=(6.6,8.7,4),c8=(128,74,10),d9=(49.5,49.2,4),a3=(72,55,15),a4=(72,55,15),a5=(75,92,15))
PP=dict(G=(141,84,4),P=(-3,6,5),T=(65,52,5),B=(88,55,40),K=(98,75,40),D=(75,55,30),Q=(92,62,40),R=(137,68,8)); HH=dict(G=21.,B=6.1,D=6.5,P=18.3,Q=6.1)
cams=list(CP); pts=list(PP); hk=list(HH)
def un(v): i=0; C={k:v[3*j:3*j+3] for j,k in enumerate(cams)}; n=3*len(cams); P={k:v[n+2*j:n+2*j+2] for j,k in enumerate(pts)}; n+=2*len(pts); return C,P,{k:v[n+j] for j,k in enumerate(hk)}
def res(v):
    C,P,Hh=un(v); r=[]
    for c,o in M.items():
        x,y,h=C[c]; h=np.radians(h)
        for k,(px,s) in o.items():
            d=P[k]-[x,y]; a=np.arctan2(d[0],d[1]); e=(a-h+np.pi)%(2*np.pi)-np.pi; r.append((e-np.arctan((px-480)/f[c]))/np.radians(1.2)); D=np.hypot(*d)
            if s: r.append((np.log(Hh[k]*f[c]/s)-np.log(max(D,1)))/.10)
    for c,(x,y,s) in CP.items(): r+=[(C[c][0]-x)/s,(C[c][1]-y)/s]
    for k,(x,y,s) in PP.items(): r+=[(P[k][0]-x)/s,(P[k][1]-y)/s]
    for k,h in HH.items(): r.append(np.log(Hh[k]/h)/.08)
    return np.array(r)
H0=dict(e4=180,c14=190,c15=130,c1=170,d10=70,c8=245,d9=235,a3=80,a4=75,a5=110)
v=np.r_[np.array([[*CP[c][:2],H0[c]] for c in cams]).ravel(),np.array([PP[k][:2] for k in pts]).ravel(),[HH[k] for k in hk]]; s=least_squares(res,v,loss='soft_l1'); C,P,Hh=un(s.x); print('cost',s.cost)
for k in cams: print(k,C[k].round(1))
for k in pts: print(k,P[k].round(1))
print({k:round(float(a),2) for k,a in Hh.items()})
r=res(s.x); i=0
for c,o in M.items():
    for k,(px,q) in o.items(): print(c,k,'bearing',round(r[i]*1.2,1),'size',round(r[i+1]*10) if q else ''); i+=2 if q else 1
