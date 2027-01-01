import numpy as np
from scipy.optimize import least_squares as ls
C0=(480,319.5)
def proj(c,P):
    x,y,z,yaw,pit,rol,f=c; P=np.asarray(P,float)-[x,y,z]; cy,sy=np.cos(yaw),np.sin(yaw); F=np.array([cy*np.cos(pit),sy*np.cos(pit),np.sin(pit)]); R=np.array([sy,-cy,0]); U=np.cross(R,F); cr,sr=np.cos(rol),np.sin(rol); R,U=R*cr+U*sr,U*cr-R*sr
    d=P@F; return np.c_[C0[0]+f*(P@R)/d,C0[1]-f*(P@U)/d]
Y=6.1
def base(h,HN=14.15,HS=14.15,l=2.,rn=10.): return {'pN':(HN,Y,h),'pS':(-HS,Y,h),'tN':(HN+l,Y,h),'tS':(-HS-l,Y,h),'bN':(HN+l+rn,Y,0),'bS':(-HS-l-rn,Y,0),'ap':(0,Y,5.3),'jN':(2.76,Y,2.5),'jS':(-2.76,Y,2.5),'gr':(0,Y,0)}
E={'pN':(415.4,345.4),'pS':(748,368.5),'tN':(377,None),'tS':(765,None),'bN':(215,455),'bS':(852,452),'ap':(602,385.8),'jN':(572.3,None),'jS':(630.8,None),'gr':(602,475)}
B={'pN':(243.5,421.5),'pS':(680,392),'tN':(215,None),'tS':(725,None),'bN':(110,515),'ap':(437,441),'jN':(391,None),'jS':(481,None)}
HE={'lNW':(420,248),'lNE':(248,284),'lSW':(777,298),'uNW':(411,140),'uNE':(263,188),'uSW':(760,211),'rN':(435,118),'rS':(610,160),'wNWt':(425,216),'wNWb':(425,239),'wSWt':(670,245),'wSWb':(670,271),'wNEt':(364,227)}
HB={'lNW':(212,354),'lSW':(700,291),'lSE':(765,344),'uNW':(229,266),'uSW':(688,183),'uSE':(748,255),'rN':(388,217),'rS':(604,180),'wNWt':(322,303),'wNWb':(322,328),'wSWt':(634,267),'wSWb':(634,290)}
def res(p):
    h=p[0]; r=[]
    q=dict(ol=p[15],zl=p[16],ou=p[17],zu=p[18],rx=p[19],zr=p[20],wt=p[21],wb=p[22])
    G=base(h,*p[23:27])
    H={}
    for a,sx in(('N',1),('S',-1)):
        for b,sy in(('W',1),('E',-1)): H['l'+a+b]=(sx*(10.82+q['ol']),sy*(3.8+q['ol']),q['zl']); H['u'+a+b]=(sx*(9.83+q['ou']),sy*(2.64+q['ou']),q['zu']); H['w'+a+b+'t']=(sx*10.02,sy*2.83,q['wt']); H['w'+a+b+'b']=(sx*10.02,sy*2.83,q['wb'])
        H['r'+a]=(sx*q['rx'],0,q['zr'])
    for cam,O,T in((p[1:8],E,HE),(p[8:15],B,HB)):
        for D,M in((O,G),(T,H)):
            k=list(D); X=proj(cam,[M[i] for i in k])
            for i,x in zip(k,X):
                u,v=D[i]; w=.25 if i in('bN','bS','gr') else 1.; r.append(w*(x[0]-u)); r.append(0 if v is None else w*(x[1]-v))
    r+= [(h-7.3)*300,(p[26]-10)*1.]
    return np.array(r)
best=None
for f in(600,900):
  for ey,by in((60,-60),(40,-30)):
    p0=[7.3, ey*.6,55,1.7,-np.pi/2-.6,.1,0,f, by*.6,50,1.7,-np.pi/2+.6,.1,0,f, 4,11.5,4.3,15.5,7,19.5,14.2,12.5,14.,14.,2.,10.]
    s=ls(res,p0,loss='soft_l1',f_scale=3,max_nfev=4000)
    if best is None or s.cost<best.cost: best=s
p=best.x; print('cost',best.cost); print('h',p[0].round(2)); print('E cam',p[1:8].round(2)); print('B cam',p[8:15].round(2)); print(dict(zip(['ol','zl','ou','zu','rx','zr','wt','wb'],p[15:].round(2))))
r=res(p)[:-2].reshape(-1,2); ks=[('E',k) for k in list(E)+list(HE)]+[('B',k) for k in list(B)+list(HB)]
print([(a+k,*x.round(1)) for (a,k),x in zip(ks,r) if abs(x).max()>4])
print('HN HS land run',p[23:27].round(2)); np.save('cam.npy',p)
