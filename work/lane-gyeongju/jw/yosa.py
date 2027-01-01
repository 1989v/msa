"""place and heading of the priests' house from photos 023 and 012 together, with the camera of 012: yosa.py"""
import sys,os,numpy as np,json; sys.path[:0]=['.',os.environ['S']+'/jw']; import jgr,juwang,rock
from scipy.optimize import least_squares
F,N,P=juwang.tuffwall(**jgr.args()); m=N.m['b']; V=np.concatenate(m.v); W=V
C3=list(rock.J['cam']['023']); print('023',np.round(C3,1),rock.J['wh']['023'])
def proj(p,X,wh):
    y,q,o=np.radians([p[3],p[4],p[5]]); f=np.array([np.cos(y)*np.cos(q),np.sin(y)*np.cos(q),np.sin(q)]); rt=np.array([np.sin(y),-np.cos(y),0]); up=np.cross(rt,f); c,k=np.cos(o),np.sin(o); rt,up=c*rt+k*up,c*up-k*rt; d=X-np.asarray(p[:3]); z=np.maximum(d@f,.1); return np.c_[wh[0]/2+p[6]*(d@rt)/z,wh[1]/2-p[6]*(d@up)/z]
old=[13.64,-43.37,2.99,109.69,4.45,0,1355]; q0=proj(old,W,(1280,854)); pick=lambda u:W[np.where(abs(q0[:,0]-u)<14,q0[:,1],1e9).argmin()]; SUM=pick(862); print('summit',SUM.round(0),proj(old,SUM[None],(1280,854)).round(0))
A12=[(283,588),(393,None),(501,None),(612,None),(745,None),(857,None),(972,None),(1090,612)]; U3=[327.5,284,235,185,120,61]
def house(h):   # h: x, y of the south-east post, heading, bay, narrow bay, height of the floor, eave, ridge, run of the eave, set-in of the ridge, depth
    t=np.radians(h[2]); R=np.array([np.cos(t+np.pi/2),np.sin(t+np.pi/2)]); Bk=-np.array([np.cos(t+np.pi),np.sin(t+np.pi)]); return lambda x,y,z:[*(np.array(h[:2])+R*x-Bk*y),z]
def res(v,full=False):
    h,p=v[:11],v[11:]; w=house(h); b,a,z0,ze,zr,e,g,D=h[3:]; L=-7*b-a
    X1=[w(-7*b+k*b,0,z0) for k in range(8)]+[w(L,0,z0),w(e,-e,ze+.9),w(L-e,-e,ze+.9),w(-g,D/2,zr),w(L+g,D/2,zr),w(-3.5*b,-e,ze)]; U1=[(u,y) for u,y in A12]+[(226,None),(1200,435),(180,436),(1047,347),(330,343),(640,478)]
    X2=[w(-k*b,0,z0) for k in range(6)]+[w(e,-e,ze+.9),w(-g,D/2,zr)]; U2=[(u,488) for u in U3]+[(371,414),(311,379)]
    d=lambda X,U,p,wh:np.array([[q[0]-u[0],0 if u[1] is None else q[1]-u[1]] for q,u in zip(proj(p,np.array(X),wh),U)])
    r1=d(X1,U1,p,(1280,854)); r2=d(X2,U2,C3,rock.J['wh']['023']); q=proj(p,SUM[None],(1280,854))
    if full: return r1.round(0).tolist(),r2.round(0).tolist(),q.round(0).tolist(),'roof',round(7*b+a+2*e,1),'x',round(D*1.+2*e,1),'centre',np.round(w(-(7*b+a)/2,D/2,0)[:2],1)
    return np.concatenate([r1.ravel()/3,r2.ravel()/2,(q[0]-[858,57])/4,[(h[2]+76.7)/1.5,(7*b+a+2*e-30)/1.,(p[2]-1.6)*3,p[5]/1.5,(z0-.45)*4,(e-1.35)*4,(g-1.5)*1.,(D-9.)*1.,(p[2]-1.6)*6]])
if __name__=='__main__':
    for x0 in([11,-38,1.6,111,5,0,1300],[14,-36,1.6,116,5,0,1200]):
        s=least_squares(res,[9.,-7.,-70.,2.95,1.6,.45,4.25,8.,1.35,1.5,9.5,*x0],x_scale=[1,1,2,.2,.3,.2,.3,.5,.2,.5,1,1,1,.2,1,1,1,50],loss='soft_l1'); print(round(s.cost,1),s.x[:11].round(2).tolist(),s.x[11:].round(2).tolist()); print(res(s.x,True))
