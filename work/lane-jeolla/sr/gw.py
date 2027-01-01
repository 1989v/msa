import numpy as np
from cam import rel,SIL,rays,D
from scipy.optimize import least_squares
def sky(x,y,h,b):
    X=x+np.sin(b)[:,None]*D; Y=y+np.cos(b)[:,None]*D; Z=rel.raw(X,Y)-rel.z0; e=np.arctan2(Z-h,np.broadcast_to(D,Z.shape)); i=e.argmax(1); n=np.arange(len(b)); return e[n,i],X[n,i],Y[n,i],Z[n,i],D[i]
W=np.where((SIL[:,0]>640)&(SIL[:,0]<752),0.,np.where((SIL[:,0]>290)&(SIL[:,0]<420),.1,1.))
out=[]
for x0 in(-330,-290,-250,-200):
    for y0 in(30,110,190):
        for yw in(168,180):
            def F(q):
                x,y,yaw,pit,f=q; h=float(rel.raw(np.array([x]),np.array([y]))[0]-rel.z0)+2; b,e=rays(SIL,yaw,pit,f*1000); s=sky(x,y,h,b)[0]; return W*(s-e)*f*1000
            try: r=least_squares(F,[x0,y0,np.radians(yw),.1,1.5],loss='soft_l1',f_scale=10,diff_step=2e-3,bounds=([-420,-60,2.4,-.25,.8],[-80,260,3.8,.6,2.6]))
            except Exception as e: continue
            out.append((r.cost,r.x))
out.sort(key=lambda t:t[0])
for c,x in out[:6]: print(round(c),np.round(x[:2]),np.round(np.degrees(x[2:4]),1),round(x[4],2))
x,y,yaw,pit,f=out[0][1]; h=float(rel.raw(np.array([x]),np.array([y]))[0]-rel.z0)+2; b,e=rays(SIL,yaw,pit,f*1000); s,X,Y,Z,d=sky(x,y,h,b); print('h',h)
for p,bb,ee,ss,xx,yy,zz,dd in zip(SIL,b,e,s,X,Y,Z,d): print(p.astype(int),round(np.degrees(bb),1),'photo',round(np.degrees(ee),1),'dem',round(np.degrees(ss),1),(int(xx),int(yy),int(zz)),int(dd),'need z',int(h+dd*np.tan(ee)))
np.save('/tmp/none.npy',[0]) if 0 else None
