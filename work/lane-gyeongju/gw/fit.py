"""camera of the autumn photograph from the corners of the rest house, and the heights that follow from it"""
import numpy as np; from scipy.optimize import least_squares
Wc=np.array([-11.5,-14.3]); eu=np.array([.888,.460]); ev=np.array([.460,-.888]); W=lambda u,v,z:np.r_[Wc+eu*u+ev*v,-13.2+z]
def proj(c,P):
    x,y,z,h,p,r,f=c; h,p,r=np.radians([h,p,r]); F=np.array([np.sin(h)*np.cos(p),np.cos(h)*np.cos(p),np.sin(p)]); R=np.cross(F,[0,0,1]); R/=np.linalg.norm(R); U=np.cross(R,F); R,U=R*np.cos(r)+U*np.sin(r),U*np.cos(r)-R*np.sin(r); d=np.asarray(P)-[x,y,z]; k=f/(d@F); return np.stack([563+(d@R)*k,750-(d@U)*k],-1)
def ray(c,q):
    x,y,z,h,p,r,f=c; h,p,r=np.radians([h,p,r]); F=np.array([np.sin(h)*np.cos(p),np.cos(h)*np.cos(p),np.sin(p)]); R=np.cross(F,[0,0,1]); R/=np.linalg.norm(R); U=np.cross(R,F); R,U=R*np.cos(r)+U*np.sin(r),U*np.cos(r)-R*np.sin(r); d=F*f+R*(q[0]-563)-U*(q[1]-750); return np.array([x,y,z]),d/np.linalg.norm(d)
t=.36
pts=[((4.6,0,8.55),(472,922)),((4.6,12.75,8.55),(459,817)),((16.15,10.85,4.32),(224,908)),((16.15,1.0,4.32),(203,1008)),((9.0,10.85,4.32),(395,900)),((9.25,1.0,4.32),(385,1000)),((.3,0,2.7),(556,1021)),((.3,12.75,2.7),(537,911))]
c0=np.array([-42.1,62.7,25.7,158.1,-17.,0.,750/np.tan(np.radians(19.5))])
A=np.array([W(*a) for a,_ in pts]); B=np.array([b for _,b in pts],float)
if __name__=='__main__':
    print('before',(proj(c0,A)-B).round(0).tolist())
    s=least_squares(lambda c:np.r_[((proj(c,A)-B)/3).ravel(),(c-c0)/[6,6,6,6,6,1.5,250]],c0,loss='soft_l1'); c=s.x; print('camera',c.round(2).tolist(),'after',(proj(c,A)-B).round(0).tolist())
    def at(q,v=None,u=None):
        o,d=ray(c,q)
        if v is not None: k=(v-(o[:2]-Wc)@ev)/(d[:2]@ev)
        else: k=(u-(o[:2]-Wc)@eu)/(d[:2]@eu)
        P=o+d*k; return [round(float(w),2) for w in((P[:2]-Wc)@eu,(P[:2]-Wc)@ev,P[2]+13.2)]
    for n,q,v in(('gable window L tl',(419,1026),.75),('L br',(441,1038),.75),('R tl',(478,1018),.75),('R br',(499,1030),.75),('gable foot left',(407,1043),.75),('gable foot right',(500,1032),.75),('gable left top',(401,1000),.75),('text l',(437,972),.75),('text r',(484,963),.75),('box window tl',(252,1049),1.1),('box window br',(308,1066),1.1),('box window right top',(320,1041),1.1),('box foot right',(395,1055),1.1),('box foot mid',(330,1083),1.1),('box corner foot',(227,1093),1.1),('eave end',(280,1100),.5),('deck corner back',(117,1106),None),('ac',(528,1028),.5)):
        print(n,at(q,v) if v is not None else None)
    dz=lambda x,y:-12.9-.0039*(x-21.4)+.019*(y+101.4)
    D=[((15.4,-50.1),(400,752)),((6.6,-51.7),(517,751)),((36.,-151.2),(615,490)),((27.4,-152.8),(700,490))]; AD=np.array([[x,y,dz(x,y)] for (x,y),_ in D]); BD=np.array([b for _,b in D],float)
    def house(q): uf,zf,za,zs,a1=q; return np.array([W(*a) for a in((4.6,0,za),(4.6,12.75,za),(a1,10.85,zf),(a1,1.,zf),(uf,10.85,zf),(uf,1.,zf),(.3,0,zs),(.3,12.75,zs))])
    q0=np.array([9.,4.32,8.55,2.7,16.15])
    f=lambda w:np.r_[((proj(w[:7],house(w[7:]))-B)/3).ravel(),((proj(w[:7],AD)-BD)/4).ravel(),(w[:7]-c0)/[10,10,15,8,8,2,500],(w[7:]-q0)/[.5,.4,.3,.4,.4]]
    s=least_squares(f,np.r_[c0,q0],loss='soft_l1'); c=s.x[:7]; print('joint camera',c.round(2).tolist(),'house',s.x[7:].round(2).tolist(),'house off',(proj(c,house(s.x[7:]))-B).round(0).tolist(),'deck off',(proj(c,AD)-BD).round(0).tolist(),'old deck off',(proj(c0,AD)-BD).round(0).tolist())
    for n,q,v in(('gable window L tl',(419,1026),.75),('L br',(441,1038),.75),('R tl',(478,1018),.75),('R br',(499,1030),.75),('gable foot left',(407,1043),.75),('gable foot right',(500,1032),.75),('gable left top',(401,1000),.75),('text l',(437,972),.75),('text r',(484,963),.75),('box window tl',(252,1049),1.1),('box window br',(308,1066),1.1),('box window right top',(320,1041),1.1),('box foot right',(395,1055),1.1),('box foot mid',(330,1083),1.1),('box corner foot',(227,1093),1.1),('eave end',(280,1100),.3),('ac',(528,1028),.5),('ac top right',(530,1020),.5)): print(n,at(q,v))
    for n,q,z in(('deck rail corner back',(117,1106),0.),('deck front corner',(160,946),0.),('steps top',(700,1000),1.),('path corner',(840,1160),3.)): o,d=ray(c,q); P=o+d*((-13.2+z-o[2])/d[2]); print(n,[round(float((P[:2]-Wc)@e),1) for e in(eu,ev)],P.round(1).tolist())
