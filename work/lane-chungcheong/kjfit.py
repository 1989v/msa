"""kjfit.py : two drone pictures (137, 138) and a beach picture (04) of Kkotji solved together; free: the cameras, the tops of both rocks, and how far the satellite leans with height"""
import numpy as np
from scipy.optimize import least_squares
sat=lambda u,v:np.array([-360+u*460/1500,200-v*360/1182]); SZ=((699,466),(699,466),(800,650))
def cam(p): 
    x,y,z,yaw,pit,roll,f=p; c,s=np.cos(yaw),np.sin(yaw); F=np.array([c*np.cos(pit),s*np.cos(pit),np.sin(pit)]); R=np.array([s,-c,0.]); U=np.cross(R,F); return np.array([x,y,z]),F,R*np.cos(roll)+U*np.sin(roll),-R*np.sin(roll)+U*np.cos(roll),f
def proj(p,X,k): C,F,R,U,f=cam(p); W,H=SZ[k]; d=np.atleast_2d(X)-C; w=np.maximum(d@F,1.); return np.c_[W/2+f*(d@R)/w,H/2-f*(d@U)/w]
# satellite pixel, height, 137, 138, 04, weight
P=[((608,632),1.8,(345,236),(326,203),None,1),((543,685),1.5,(335,224),(302,181),None,1),((812,682),1.5,None,(232,278),None,1),((700,812),1.,None,(188,206),None,.6),
   ((890,640),2.5,(186,307),(287,330),(134,440),1),((1030,688),1.,None,(142,436),None,.5)]
def unpack(v):
    f=v[0]; return [np.r_[v[1:7],f],np.r_[v[7:13],f],v[13:20]],v[20:23],v[23:26],v[26:28],v[28:31]
def res(v,full=False):
    C,T1,T2,lean,B2=unpack(v); out=[]; rep=[]
    def add(X,obs,w,name):
        for k,q in enumerate(obs):
            if q is not None: e=proj(C[k],X,k)[0]-q; rep.append((name,(137,138,4)[k],np.round(e,1))); out.extend(e/4*w)
    for a,z,*o,w in P: add(np.r_[sat(*a)-lean*z,z],o,w,a)
    add(T1,((205,214),(280,245),(143.6,248)),1.5,'T1'); add(T2,((485,155),(433,113),(552,228)),1.5,'T2')
    add(np.r_[B2[:2],3.5],((500,234),(450,188),None),1,'front of the large rock'); add(np.r_[-326.,243,3],(None,(672,142),None),.7,'breakwater')
    for k,h in((0,133),(2,396)): Cm,F,R,U,f=cam(C[k]); H=SZ[k][1]; e=H/2+f*np.tan(C[k][4]+.0006*np.sqrt(max(Cm[2],1)))-h; rep.append(('horizon',k,round(e,1))); out.append(e/1.5)
    a=np.r_[sat(872,592)]; out.extend((T1[:2]-(a-lean*T1[2]))/3); b=np.r_[sat(447,455)]; out.extend((T2[:2]-(b-lean*T2[2]))/5); out.extend((B2[:2]-(sat(548,462)-lean*6))/5)
    out.extend(lean/.25); out.extend([C[k][5]*25 for k in range(3)]); out.append((v[0]-500)/80); out.append((C[2][2]-7)/3); out.append((C[2][6]-1100)/500)
    return rep if full else np.array(out)
if __name__=='__main__':
    best=None
    for y4 in(40,90,140):
        for py in(60,110):
            v0=np.r_[500,[10,py,45,np.pi+.2,-.18,0],[20,50,85,np.pi+.1,-.5,0],[130,y4,7,np.pi+.15,.06,0,1200],[-92,10,21],[-222,62,33],[0,0],[-192,58,3]]
            s=least_squares(res,v0,loss='soft_l1',x_scale=np.r_[50,[20,20,10,.1,.1,.03]*2,[30,30,3,.1,.1,.03,200],[5,5,5],[5,5,5],[.2,.2],[5,5,1]],max_nfev=400)
            if best is None or s.cost<best.cost: best=s
    v=best.x; C,T1,T2,lean,B2=unpack(v); print('cost',round(best.cost,1),'lean',lean.round(3),'small top',T1.round(1),'large top',T2.round(1),'large front',B2.round(1))
    for k,c in zip((137,138,4),C): W,H=SZ[(137,138,4).index(k)]; print(k,c[:3].round(1),np.degrees(c[3:6]).round(1),'f',round(c[6]),'vfov',round(2*np.degrees(np.arctan(H/2/c[6])),2))
    for r in res(v,True): print('  ',*r)
    import os; np.save(os.environ['S']+'/kjfit.npy',v)
