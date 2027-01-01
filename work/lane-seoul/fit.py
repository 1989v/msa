import numpy as np
from scipy.optimize import least_squares
R=lambda x,y:(70+x/2.7,120+y/2.7); N=lambda x,y:(x/2.,y/2.)
# world unknowns
K=['X','Y','h','hb','Al','Bl','zl','Au','Bu','zu','Xr','zr','run','zm','hf','hr','rg','xa','zq','zs']
x0=np.array([13.5,6.15,7.6,1.35,14.6,7.6,13.,14.,6.9,17.5,7.4,20.,9.2,14.5,4.72,5.08,.85,0,0,0])
def world(p):
    w=dict(zip(K,p)); r=[]; n=[]
    a=lambda L,P,q,s=1.:L.append((np.array(P,float),np.array(q),s))
    X,Y,h=w['X'],w['Y'],w['h']; rr=2.765; g=w['rg']; xa,zq=w['xa'],w['zq']
    a(r,(xa,Y,zq+w['hr']),R(825,808)); a(r,(xa,Y,zq+w['hr']+g),R(835,770)); a(r,(xa+rr,Y,zq+1.5),R(709,965)); a(r,(xa-rr,Y,zq+2.2),R(915,900)); a(r,(xa+rr+g,Y,zq+1.5),R(688,965)); a(r,(xa-rr-g,Y,zq+2.2),R(942,895))
    a(r,(X,Y,h),R(352,740)); a(r,(-X,Y,h),R(1412,700)); a(r,(X,Y,h+w['hb']),R(352,690)); a(r,(-X,-Y,h),R(1648,745)); a(r,(-X,-Y,h+w['hb']),R(1670,662))
    a(r,(X+w['run'],Y,w['zs']),R(40,992)); a(r,(-X-w['run'],Y,w['zs']),R(1845,992))
    a(r,(w['Al'],w['Bl'],w['zl']),R(300,537)); a(r,(-w['Al'],w['Bl'],w['zl']),R(1400,428)); a(r,(-w['Al'],-w['Bl'],w['zl']),R(1757,547))
    a(r,(w['Au'],w['Bu'],w['zu']),R(333,345)); a(r,(-w['Au'],w['Bu'],w['zu']),R(1412,203)); a(r,(-w['Au'],-w['Bu'],w['zu']),R(1737,340))
    a(r,(w['Xr'],0,w['zr']),R(765,236)); a(r,(-w['Xr'],0,w['zr']),R(1297,165))
    for x,u,v in((10.52,567,500),(7.38,668,494),(3.53,800,487),(-3.53,1048,465),(-7.38,1203,449),(-10.52,1335,432)): a(r,(x,3.14,w['zm']),R(u,v))
    fr=2.465
    a(n,(xa,-Y,w['hf']),N(945,882)); a(n,(xa,-Y,w['hf']+g),N(945,850)); a(n,(xa-fr,-Y,0.),N(850,1052)); a(n,(xa+fr,-Y,0.),N(1040,1052)); a(n,(xa-fr-g,-Y,0.),N(806,1058)); a(n,(xa+fr+g,-Y,0.),N(1086,1058))
    a(n,(-X,-Y,h),N(440,812)); a(n,(X,-Y,h),N(1415,770)); a(n,(X,-Y,h+w['hb']),N(1405,733)); a(n,(-X,-Y,h+w['hb']),N(455,775),.5)
    a(n,(-w['Al'],-w['Bl'],w['zl']),N(400,640)); a(n,(w['Al'],-w['Bl'],w['zl']),N(1468,590)); a(n,(-w['Au'],-w['Bu'],w['zu']),N(443,508)); a(n,(w['Au'],-w['Bu'],w['zu']),N(1405,462))
    return r,n
def proj(c,P,ctr):
    f,x,y,z,yaw,pit,rol=c; f*=1000; P=np.atleast_2d(P)-(x,y,z); cy,sy=np.cos(yaw),np.sin(yaw); fw=np.array([sy*np.cos(pit),cy*np.cos(pit),np.sin(pit)]); rt=np.array([cy,-sy,0]); up=np.cross(rt,fw); cr,sr=np.cos(rol),np.sin(rol); rt,up=cr*rt+sr*up,-sr*rt+cr*up; d=P@fw; return np.c_[ctr[0]+f*(P@rt)/d,ctr[1]-f*(P@up)/d]
CR,CN=(480,320),(480,360)
def res(v):
    r,n=world(v[:20]); e=[]
    for L,c,ctr in((r,v[20:27],CR),(n,v[27:34],CN)):
        q=proj(c,np.array([a for a,_,_ in L]),ctr); e+=[(q-np.array([b for _,b,_ in L]))*np.array([s for *_,s in L])[:,None]]
    pri=(v[:20]-x0)/np.array([1.5,.8,2,.3,.8,1.2,5,1,1.2,5,1.5,5,3,5,.12,.12,.3,1,.6,1]); return np.r_[np.concatenate(e).ravel(),pri]
if __name__=='__main__':
    best=None
    for yr in(2.6,2.9,-2.7):
        for dn in(25,40):
            v0=np.r_[x0,[1.0,-60*np.sin(yr) if 0 else 25*np.sign(-1),65,2,np.pi+.35,.1,0],[.6,-3,-6-dn,1.6,0,.2,0]]
            for sx in(-1,1):
                v=v0.copy(); v[18]=sx*25; v[21]=np.pi+sx*(-.35)*-1*(-1); 
                try: s=least_squares(res,v,loss='soft_l1',f_scale=3,max_nfev=3000,x_scale=np.maximum(np.abs(v),.1))
                except Exception as ex: continue
                if best is None or s.cost<best.cost: best=s
    v=best.x; print('cost',best.cost); print({k:round(float(a),2) for k,a in zip(K,v)}); print('cam r',v[20:27].round(3)); print('cam n',v[27:34].round(3)); e=res(v)[:-20].reshape(-1,2); print(np.linalg.norm(e,axis=1).round(1)); np.save(__import__('os').environ['S']+'/fit.npy',v)
