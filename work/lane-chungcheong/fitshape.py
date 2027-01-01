"""library outline from two photographs at once: lib/b.jpg (near, south-east) and cm/s11.jpg (across the lake, camera known from the stage). Frame of fitlib"""
import numpy as np,os
from scipy.optimize import least_squares
from fitlib import rot,seg,W2,ver,SWb
TB=np.array([(392.5,27),(480,118),(585,230),(620,266),(652,291),(680,310),(700,323),(720,334),(740,346),(760,357),(780,366),(795,370.5),(820,377),(840,379),(860,376.5),(880,370.5),(893,364)]); BB_=np.array([(259,194),(440,344),(480,370),(540,415),(600,440),(620,450),(700,487),(760,498.4),(800,501),(840,499.5),(860,495.5),(880,490),(900,480),(913,470)])
TL=np.array([(104,349),(120,357.5),(133,363),(150,371),(170,378.5),(180,381),(200,385.5),(220,388.7),(240,390),(260,390),(280,389),(300,386),(320,381.8),(346,376.5)]); BL=np.array([(85,381),(100,390),(115,397),(120,400)]); NWL=(327,357); NEe=[(346.2,385),(347.,400)]
A_=np.radians(68.6); ca,sa=np.cos(A_),np.sin(A_)
def loc(w): d=np.asarray(w[:2],float)-[-164.8,-15.8]; return np.array([ca*d[0]+sa*d[1],-sa*d[0]+ca*d[1]])
E0=np.array([237.71,-240.63,-3.41]); G0=np.array([215.38,-220.96,.42]); e,g=loc(E0),loc(G0); F0=640/2/np.tan(np.radians(29.35/2)); d=np.r_[g-e,G0[2]-E0[2]]; Y0,P0=np.arctan2(d[0],d[1]),np.arctan2(d[2],np.hypot(d[0],d[1]))
def proj(P,c,o): s,u,f=rot(*c[3:6]); d=np.atleast_2d(P)-c[:3]; z=np.maximum(d@f,.5); return np.c_[o[0]+c[6]*(d@s)/z,o[1]-c[6]*(d@u)/z]
def sag(X,xs,xn,zs,zn,x0,z0,ps,pn): return z0+np.where(X<x0,(zs-z0)*(np.abs(X-x0)/(x0+xs))**ps,(zn-z0)*(np.abs(X-x0)/(xn-x0))**pn)
N=[*'As An hAs hAn tx tz tps tpn Bs Bn hBs hBn bx bz bps bpn hNW hSWb dz Xsw Xnw'.split()]
C0=np.load(os.environ['S']+'/fitlib.npy')[:7]
def split(v): return v[:7],dict(zip(N,v[7:7+len(N)])),v[7+len(N):]
def parts(v):
    c,p,l=split(v); X=np.linspace(-p['As'],p['An'],90); Y=np.linspace(-p['Bs'],p['Bn'],90); return c,p,np.r_[e,E0[2]-p['dz'],Y0+l[0],P0+l[1],l[2],F0*(1+l[3])],np.c_[X,0*X-W2,sag(X,p['As'],p['An'],p['hAs'],p['hAn'],p['tx'],p['tz'],p['tps'],p['tpn'])],np.c_[Y,0*Y-W2,sag(Y,p['Bs'],p['Bn'],p['hBs'],p['hBn'],p['bx'],p['bz'],p['bps'],p['bpn'])]
def res(v):
    c,p,cl,Tp,Bt=parts(v); o=[]; B=(480.,323.5); L=(480.,320.); pt,pb=proj(Tp,c,B),proj(Bt,c,B); lt,lb=proj(Tp,cl,L),proj(Bt,cl,L); k=2.5
    o+=[(pt[0]-TB[0])*1.5,(pt[-1]-TB[-1])*1.5,(pb[0]-BB_[0])*1.5,proj((-p['Xsw'],W2,p['hSWb']),c,B)[0]-SWb]+list(seg(TB[1:-1],pt))+list(seg(BB_[1:],pb))
    o+=[(lt[0]-TL[0])*k*1.5,(lt[-1]-TL[-1])*k*1.5,(lb[0]-BL[0])*k*1.5,(proj((p['Xnw'],W2,p['hNW']),cl,L)[0]-NWL)*k]+[x*k for x in seg(TL[1:-1],lt)]+[x*k for x in seg(BL[1:],lb)]
    for a,b in ver: s_,u_,f_=rot(*c[3:6]); vz=np.array([c[6]*s_[2],-c[6]*u_[2]]); q=f_[2]; a,b=np.array(a,float),np.array(b,float); n=b-a; n/=np.linalg.norm(n); z=vz-q*(a-np.array(B)); z/=np.linalg.norm(z); o.append(np.array([n[0]*z[1]-n[1]*z[0]])*40)
    o.append([(p['As']-41.5)*.3,(p['An']-40.5)*.5,(p['bz']-1)*.5,(p['tps']-2)*1.,(p['tpn']-2)*1.,(p['bps']-2)*1.,(p['bpn']-2)*1.,(c[2]-2.2)*1.5,(p['dz']-4.6)*3,(p['Xsw']-46)*.3,(p['Xnw']-45)*2,(p['Bs']-47)*.2,(p['Bn']-46)*.5,*((c-C0)*[20,20,20,2000,2000,2000,2]),*(np.array(v[7+len(N):])*[10,10,30,5])]); return np.concatenate([np.ravel(x) for x in o])
if __name__=='__main__':
    b0=np.load(os.environ['S']+'/fitlib.npy'); s=b0[7:]; best=None
    for tx in(0.,12.):
        for bx in(0.,8.):
            v0=np.r_[b0[:7],s[0],s[1],s[2],s[3],tx,12.5,2,2,46,46,13,6,bx,1.2,2,2,26,13,4.6,44.3,45,0,0,0,0]; r=least_squares(res,v0,loss='soft_l1',f_scale=2,x_scale=np.r_[np.maximum(np.abs(v0[:-4]),.3),.01,.01,.01,.02],max_nfev=900); print(round(r.cost,1),{k:round(float(x),2) for k,x in split(r.x)[1].items()}); best=r if best is None or r.cost<best.cost else best
    c,p,cl,Tp,Bt=parts(best.x); print('camB',c.round(3),'fov',np.degrees(2*np.arctan(323.5/c[6])).round(2)); print('lake cam corr',split(best.x)[2].round(4)); f=lambda a:np.abs(a).max(0).round(1)
    print('worst near top/foot',f(seg(TB[1:-1],proj(Tp,c,(480.,323.5)))),f(seg(BB_[1:],proj(Bt,c,(480.,323.5)))),'lake',f(seg(TL[1:-1],proj(Tp,cl,(480.,320.)))),f(seg(BL[1:],proj(Bt,cl,(480.,320.)))))
    for n,q,cc,o in(('b SE',TB[0],0,0),): pass
    print('ends lake',proj(Tp[[0,-1]],cl,(480.,320.)).round(1).tolist(),TL[[0,-1]].tolist(),'foot',proj(Bt[[0,-1]],cl,(480.,320.)).round(1).tolist()); print('ends near',proj(Tp[[0,-1]],c,(480.,323.5)).round(1).tolist(),proj(Bt[[0,-1]],c,(480.,323.5)).round(1).tolist())
    np.save(os.environ['S']+'/fitshape.npy',best.x)
    Ri=lambda p_,cc,o,y:(lambda s_,u_,f_:(lambda d_:cc[:3]+d_*(y-cc[1])/d_[1])(f_*cc[6]+s_*(p_[0]-o[0])-u_*(p_[1]-o[1])))(*rot(*cc[3:6]))
    print('penthouse on Y=-19.5 from the lake',[Ri(q,cl,(480.,320.),-19.5).round(1).tolist() for q in((136,363),(149,364),(313,368.5))],'near',[Ri(q,c,(480.,323.5),-19.5).round(1).tolist() for q in((793,337),(655,288))])
    print('dark panes',[(lambda w:[round(float(w[0]),1),round(float(w[2]),1)])(Ri(q,cl,(480.,320.),-26.1)) for q in((130,378),(144.5,378),(115,386),(125,388),(121.5,391),(139,390),(140,394),(120,395),(129,393.5),(138,395),(146,392),(158.8,387),(155,395),(162.5,394),(167,398),(170,398),(185,394),(179,386),(203,397),(218,397))])

    print('ground points near',{n:Ri2(q).round(1).tolist() for n,q in dict(gb_right=(597,530),gb_left=(281,530),yard_l=(210,545),yard_near=(462,605),yard_r=(620,600),stair_r=(172,547),stair_l=(0,547),seat_fl=(372,550),seat_fr=(512,550)).items()}) if (Ri2:=lambda q:(lambda s_,u_,f_:(lambda d_:c[:3]+d_*(.45-c[2])/d_[2])(f_*c[6]+s_*(q[0]-480)-u_*(q[1]-323.5)))(*rot(*c[3:6]))) else 0
    print('penthouse right edge near, by Y',[(y,Ri((793,337),c,(480.,323.5),y).round(1).tolist()) for y in(-17.,-19.5,-21.5,-23.)])
    print('SW foot',proj((-p['Xsw'],W2,p['hSWb']),c,(480.,323.5)).round(1),SWb)
