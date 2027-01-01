"""both library photos at once. Four corners of their own height: SE and SW (south end), NE and NW. Frame of fitlib; photo a looks from the north-west, so its points live in the frame turned half round"""
import numpy as np,os,fitlib as L
from fitlib import rot,zc,seg
from scipy.optimize import least_squares
W2=L.W2
A=dict(c=(480.,360.5),top=np.array([(532.5,28),(600,182),(650,292),(700,390),(750,472),(800,530),(815,536),(840,515)]),bot=np.array([(455.5,323.5),(500,380),(550,447),(600,510),(650,565),(700,612),(750,647),(800,667),(825,670),(850,655),(867,607)]),
       ver=[((510,170),(492,345)),((900,595),(912,720)),((676,615),(677.5,695)),((306,580),(300,645)),((245,190),(183,720))],far_top=(55,350),far_line=[(270,425),(175,483),(90,530)])
B=dict(c=(480.,323.5),top=L.top,bot=L.bot,ver=L.ver,far_bot=(18,374.5),far_line=[(199,245),(150,287),(115,316),(60,352)],far_ridge=(112,262))
def proj(P,c,o): s,u,f=rot(*c[3:6]); d=np.atleast_2d(P)-c[:3]; z=np.maximum(d@f,.5); return np.c_[o[0]+c[6]*(d@s)/z,o[1]-c[6]*(d@u)/z]
# shape of one long side, near end first: At Af (top x), hAt hAf, tx tz tp, Bn Bf, hBn hBf, bx bz bp
def res(v,parts=False):
    cb,ca,sb,sa=v[:7],v[7:14],v[14:28],v[28:42]; dz=v[42]; o=[]
    for D,c,s,t in((B,cb,sb,sa),(A,ca,sa,sb)):
        T,Q=L.front(s); pt,pb=proj(T,c,D['c']),proj(Q,c,D['c']); e=[(pt[0]-D['top'][0])*1.5,(pt[-1]-D['top'][-1])*1.2,(pb[0]-D['bot'][0])*1.5]; e+=list(seg(D['top'][1:-1],pt))+list(seg(D['bot'][1:],pb))
        # far corners of the near end belong to the other long side, seen turned half round: its far end is this near end
        FT=np.array([-t[1],W2,t[3]]); FB=np.array([-t[8],W2,t[10]]); u=np.linspace(0,1,20)[:,None]; NT=np.array([-s[0],-W2,s[2]]); NB=np.array([-s[7],-W2,s[9]]); eb=proj(NB+(FB-NB)*u,c,D['c']); et=proj(NT+(FT-NT)*u,c,D['c'])
        if 'far_bot' in D: e.append(proj(FB,c,D['c'])[0]-D['far_bot'])
        if 'far_top' in D: e.append(proj(FT,c,D['c'])[0]-D['far_top'])
        if 'far_ridge' in D: e+=list(seg(np.array([D['far_ridge']],float),et))
        e+=list(seg(np.array(D['far_line'],float),eb)*.35)
        for a,b in D['ver']: s_,u_,f_=rot(*c[3:6]); vz=np.array([c[6]*s_[2],-c[6]*u_[2]]); k=f_[2]; a,b=np.array(a,float),np.array(b,float); n=b-a; n/=np.linalg.norm(n); z=vz-k*(a-np.array(D['c'])); z/=np.linalg.norm(z); e.append(np.array([n[0]*z[1]-n[1]*z[0]])*40)
        o+=e
    o.append([(sb[0]-41)*.8,(sb[1]-41)*.8,(sa[0]-41)*.8,(sa[1]-41)*.8,(sb[12]-1.)*1.,(sa[12]-1.)*.5,(sb[6]-2)*2,(sb[13]-2)*2,(sa[6]-2)*2,(sa[13]-2)*2,(cb[2]-2.2)*1.5,(ca[2]-dz-1.7)*2.5,dz*.3,(sb[7]-46)*.25,(sb[8]-46)*.25,(sa[7]-46)*.25,(sa[8]-46)*.25,(sb[4])*.1,(sa[4])*.1,sb[11]*.1,sa[11]*.1]); return np.concatenate([np.ravel(x) for x in o])
if __name__=='__main__':
    b0=np.load(os.environ['S']+'/fitlib.npy'); best=None
    for x,y in((-65,-55),(-60,-70),(-80,-50)):
        for h in(19.,24.):
            v0=np.r_[b0[:7],[x,y,3.,np.arctan2(-20-x,-20-y),.35,0,650],b0[7:],[41,41,h,20,0,13,2,46,46,h-11,7,0,1.5,2.],1.]; r=least_squares(res,v0,loss='soft_l1',f_scale=2,x_scale=np.maximum(np.abs(v0),.3),max_nfev=800); print(round(r.cost,1),'camA',r.x[7:14].round(2),'dz',r.x[42].round(2)); best=r if best is None or r.cost<best.cost else best
    n='At Af hAt hAf tx tz tp Bn Bf hBn hBf bx bz bp'.split(); print('east side, south end first',dict(zip(n,best.x[14:28].round(1)))); print('west side, north end first',dict(zip(n,best.x[28:42].round(1)))); print('worst',np.abs(res(best.x)).max().round(1)); np.save(os.environ['S']+'/fitlib2.npy',best.x)
