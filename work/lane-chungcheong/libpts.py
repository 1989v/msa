import numpy as np,os
from fitlib import *
v=np.load(os.environ['S']+'/fitlib.npy'); c,s=v[:7],v[7:]; S_,U_,F_=rot(*c[3:6]); ray=lambda p:(lambda d:d/np.linalg.norm(d))(F_*c[6]+S_*(p[0]-CX)-U_*(p[1]-CY))
def onz(p,z=0.): d=ray(p); return c[:3]+d*(z-c[2])/d[2]
def ony(p,y): d=ray(p); return c[:3]+d*(y-c[1])/d[1]
def onx(p,x): d=ray(p); return c[:3]+d*(x-c[0])/d[0]
low_=lambda X:zc(np.asarray(X,float),-s[7],s[8],s[9],s[10],s[11],s[12],s[13])
def under(p):
    d=ray(p); t=np.linspace(2,160,8000); P=c[:3]+t[:,None]*d; k=np.nonzero((P[:,2]>=low_(P[:,0]))&(np.abs(P[:,0])<47))[0]; return P[k[0]] if len(k) else None
world=lambda P:(lambda a:np.array([np.cos(a)*P[0]-np.sin(a)*P[1]-164.8,np.sin(a)*P[0]+np.cos(a)*P[1]-15.8,P[2]]))(np.radians(68.6))
if __name__=='__main__':
    f=lambda P:None if P is None else np.round(P,1)
    print('fov',np.degrees(2*np.arctan(CY/c[6])),'cam',f(world(c[:3])),'aim',f(world(c[:3]+F_*40)))
    print('underside: stone corner',f(under((312,352))),'column tops',[f(under(p)) for p in((387,331),(475,392),(552,435))],'recess',[f(under(p)) for p in((181,328),(244,370),(97,375),(133,396),(125,425))])
    print('soffit lamps',[f(under(p)) for p in((230,271),(313,307),(278,344))])
    print('glass box right foot',f(onz((597,530))),'head',f(ony((597,448),onz((597,530))[1])),'near corner top if same face',f(ony((400,427),onz((597,530))[1])),'left end',f(onz((281,530))))
    for n,p in dict(yard_l=(210,545),yard_near=(462,605),yard_r=(620,600),stairs_foot_r=(172,547),stairs_foot_l=(0,547),seat_fl=(372,550),seat_fr=(512,550),seat_br=(535,552),pave_r=(700,640),bench=(640,565)).items(): print(n,f(onz(p)),f(world(onz(p))))
    q=onz((172,547)); print('stairs head at heights',[(h,f(onz((138,437),h)),f(onz((0,433),h))) for h in(2.2,2.6,3.0,3.4)])
