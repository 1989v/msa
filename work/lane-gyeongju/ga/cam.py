"""cameras of three photographs, solved from the bridge itself. local axes: X along (NE +), Y to the beach, Z over the sea"""
import numpy as np,sys; from scipy.optimize import least_squares
H=float(sys.argv[1]) if len(sys.argv)>1 else 116.5; D=12.
P=dict(
 p03=((1920,1080),[((250,-D,H),962,463),((250,D,H),1002,462),((-250,-D,H),693,398.5),((-250,D,H),721,397.5),
  ((273,-35,5.5),945,682),((273,35,5.5),1060,668-3),((227,-35,5.5),908,664),((-227,-35,5.5),707,535),((-273,-35,5.5),663,527),((-227,35,5.5),759,528),
  ((498,-38,5.5),1196,829),((498,38,5.5),1350,800),((412,-38,5.5),1080,765)],(560,40,160,.0,-.1,0,1500.)),
 p04=((1920,1232),[((250,-D,H),1029,400),((250,D,H),1123,402),((-250,-D,H),607,518),((-250,D,H),679,519),
  ((273,-35,5.8),969,850),((227,-35,5.8),913,850),((273,35,5.8),1126,850),((498,-38,5.8),1253,857),((412,-38,5.8),1125,857),((498,38,5.8),1522,857),((-227,-35,5.8),562,850)],(700,-250,3,0,0,0,2500.)),
 p10=((1920,799),[((250,-D,H),1172,289),((250,D,H),1212,290),((-250,-D,H),702,329),((-250,D,H),740,330),
  ((273,-35,5.8),1162,506),((273,35,5.8),1272,506),((227,-35,5.8),1108,506),((498,-38,5.8),1452,512),((498,38,5.8),1574,513)],(900,-700,3,0,0,0,4000.)))
def proj(v,X,wh):
    x,y,z,az,el,ro,f=v; X=np.asarray(X,float)-[x,y,z]; F=np.array([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)]); R=np.array([np.sin(az),-np.cos(az),0]); U=np.cross(R,F); a,b,c=X@R,X@U,X@F; u,w=f*a/c,-f*b/c; return np.c_[wh[0]/2+u*np.cos(ro)-w*np.sin(ro),wh[1]/2+u*np.sin(ro)+w*np.cos(ro)]
if __name__=='__main__':
    for k,(wh,pt,v0) in P.items():
        X=[p[0] for p in pt]; uv=np.array([p[1:] for p in pt],float); best=None
        for d in(400,700,1100,1800,3000):
            for a in(0,-15,-30,-45,-60):
                for z in(3,60,200):
                    e=np.array([250+d*np.cos(np.radians(a)),d*np.sin(np.radians(a)),z]); az=np.arctan2(-e[1],-e[0]+100); r=least_squares(lambda v:(proj(v,X,wh)-uv).ravel(),(*e,az,-z/d*.6,0,1.2*d+500),x_scale=(100,100,30,.1,.1,.02,500),loss='soft_l1',f_scale=3,max_nfev=300)
                    if (best is None or r.cost<best.cost) and r.x[6]>300: best=r
        v=best.x; print(k,'eye',v[:3].round(1),'az',np.degrees(v[3]).round(2),'el',np.degrees(v[4]).round(2),'roll',np.degrees(v[5]).round(2),'f',v[6].round(0),'vfov',np.degrees(2*np.arctan(wh[1]/2/v[6])).round(1),'cost',best.cost.round(1)); e=proj(v,X,wh)-uv; print('   ',[tuple(q) for q in e.round(1)])
