import numpy as np,os,fitlib as L,fitlib2 as F
from scipy.optimize import least_squares
from PIL import Image,ImageDraw
np.set_printoptions(suppress=True,linewidth=220,precision=2)
S=os.environ['S']; vb=np.load(S+'/fitlib.npy'); sb=vb[7:]; A=F.A; SWt,SWb,NEt,NEb=24.6,sb[9],sb[3],sb[10]
def side(w): At,hAt,tx,tz,Bn,hBn,bx,bz,hst=w; return np.array([At,sb[0],hAt,hst,tx,tz,1.94,Bn,sb[7],hBn,SWb,bx,bz,2.15])
def res(v):
    c,s,dz=v[:7],side(v[7:16]),v[16]; off=np.array([0,0,dz]); T,Q=L.front(s); pt,pb=F.proj(T+off,c,A['c']),F.proj(Q+off,c,A['c']); NB=np.array([-s[7],-L.W2,s[9]])+off; FB=np.array([-sb[8],L.W2,NEb])+off; u=np.linspace(0,1,30)[:,None]
    o=[(pt[0]-A['top'][0])*1.5,(pt[-1]-A['top'][-1])*1.2,(pb[0]-A['bot'][0])*1.5,(F.proj(np.array([-sb[1],L.W2,NEt])+off,c,A['c'])[0]-A['far_top'])]; o+=list(F.seg(A['top'][1:-1],pt))+list(F.seg(A['bot'][1:],pb))+list(F.seg(np.array(A['far_line'],float),F.proj(NB+(FB-NB)*u,c,A['c'])))
    hz=360.5+c[6]*np.tan(c[4]); o.append([(hz-(709-42*c[2]/1.72))*.5,(c[2]-1.65)*6,c[5]*60,(s[0]-41)*.8,(s[7]-46.7)*.6,s[4]*.15,s[11]*.15,(s[3]-24.6)*1.,(s[5]-13.3)*.5,(s[12]-1.45)*.5])
    for a,b in A['ver']: s_,u_,f_=F.rot(*c[3:6]); vz=np.array([c[6]*s_[2],-c[6]*u_[2]]); k=f_[2]; a,b=np.array(a,float),np.array(b,float); n=b-a; n/=np.linalg.norm(n); z=vz-k*(a-np.array(A['c'])); z/=np.linalg.norm(z); o.append(np.array([n[0]*z[1]-n[1]*z[0]])*40)
    return np.concatenate([np.ravel(x) for x in o])
if __name__=='__main__':
    best=min((least_squares(res,np.array([x,y,1.7,np.arctan2(-20-x,-20-y),.35,0,f,41,h,0,13,46,h-11,0,1.5,24.6,0.]),loss='soft_l1',f_scale=2,x_scale=np.array([60,60,2,1,.4,.1,700,41,25,10,13,46,12,10,2,24,2.]),max_nfev=900) for x,y in((-65,-55),(-80,-60)) for f in(650,900) for h in(24,32)),key=lambda r:r.cost)
    v=best.x; print('cost',best.cost,'worst',np.abs(res(v)).max(),'\ncam',v[:7],'\nAt hAt tx tz Bn hBn bx bz hSW',v[7:16],'dz',v[16]); np.save(S+'/fitnw.npy',v)
    c,s,off=v[:7],side(v[7:16]),np.array([0,0,v[16]]); im=Image.open(S+'/ref/sj/lib/a.jpg').convert('RGB'); d=ImageDraw.Draw(im); T,Q=L.front(s); l=lambda P,k=(255,0,0):d.line([tuple(q) for q in F.proj(np.array(P,float)+off,c,A['c'])],fill=k,width=2); l(T); l(Q); l([(-s[0],-L.W2,s[2]),(-sb[1],L.W2,NEt)]); l([(-s[7],-L.W2,s[9]),(-sb[8],L.W2,NEb)]); im.save(S+'/q/sjfit2.jpg',quality=90)
