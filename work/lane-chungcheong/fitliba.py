import numpy as np,os,fitlib as L,fitlib2 as F
from scipy.optimize import least_squares
A=F.A
def res(v,ends=True):
    c,s,far=v[:7],v[7:21],v[21:25]; T,Q=L.front(s); pt,pb=F.proj(T,c,A['c']),F.proj(Q,c,A['c']); o=[(pt[0]-A['top'][0])*1.5,(pt[-1]-A['top'][-1])*1.2,(pb[0]-A['bot'][0])*1.5]; o+=list(F.seg(A['top'][1:-1],pt))+list(F.seg(A['bot'][1:],pb))
    FT=np.array([-far[0],L.W2,far[1]]); FB=np.array([-far[2],L.W2,far[3]]); u=np.linspace(0,1,20)[:,None]; NB=np.array([-s[7],-L.W2,s[9]]); o.append(F.proj(FT,c,A['c'])[0]-A['far_top']); o+=list(F.seg(np.array(A['far_line'],float),F.proj(NB+(FB-NB)*u,c,A['c'])))
    for a,b in A['ver']: s_,u_,f_=F.rot(*c[3:6]); vz=np.array([c[6]*s_[2],-c[6]*u_[2]]); k=f_[2]; a,b=np.array(a,float),np.array(b,float); n=b-a; n/=np.linalg.norm(n); z=vz-k*(a-np.array(A['c'])); z/=np.linalg.norm(z); o.append(np.array([n[0]*z[1]-n[1]*z[0]])*80)
    hz=360.5+c[6]*np.tan(c[4])+(541-480)*np.tan(c[5])*-1; o.append([(hz-(709-42*c[2]/1.72))*.5])   # a person on the forecourt gives the horizon
    o.append([(s[0]-41)*.8,(s[1]-41)*.8,(s[6]-2)*2,(s[13]-2)*2,(c[2]-1.65)*6.,(s[7]-46)*.25,(s[8]-46)*.25,s[4]*.1,s[11]*.1,(s[12]-.8)*.5,(far[0]-41)*.5,(far[2]-46)*.25]); return np.concatenate([np.ravel(x) for x in o])
if __name__=='__main__':
    for x,y in((-65,-55),(-60,-70),(-80,-50),(-70,-40)):
        v0=np.array([x,y,2.,np.arctan2(-20-x,-20-y),.35,0,650,41,41,22,20,0,13,2,46,46,11,7,0,1.,2.,41,20,46,6.]); r=least_squares(res,v0,loss='soft_l1',f_scale=2,x_scale=np.maximum(np.abs(v0),.3),max_nfev=800); print(round(r.cost,1),'cam',r.x[:7].round(2),'side',r.x[7:21].round(1),'far end top x,h bottom x,h',r.x[21:].round(1),'worst',np.abs(res(r.x)).max().round(1))
    np.save(os.environ['S']+'/fitliba.npy',r.x)
