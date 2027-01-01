import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from pose import proj; import numpy as np; from scipy.optimize import least_squares
E_,W_=(410,168),(358,178)
def solve(obs,W,H,hor,f0,starts,box,extra=None):
    best=None
    def r(p):
        q=p[:7]; zb=p[7]; X=np.array([(*o[0][:2],zb if o[0][2]=='b' else o[0][2]) for o in obs],float); U=np.array([o[1] for o in obs],float); w=np.array([o[2] if len(o)>2 else(1,1) for o in obs],float); e=((proj(q,X,W,H)-U)*w).ravel()
        F=np.array([[q[0]+np.sin(q[3]+a)*1e6,q[1]+np.cos(q[3]+a)*1e6,q[2]] for a in(-.35,.35)]); s=proj(q,F,W,H); return np.r_[e,[1.5*(np.interp(s[i,0],[0,W],hor)-s[i,1]) for i in(0,1)],(q[6]-f0)/12,(zb-11.5)/.15]
    for s in starts:
        try: o=least_squares(r,[*s,f0,11.5],x_scale=[10,10,5,.05,.05,.02,50,3],loss='soft_l1',f_scale=6,bounds=(box[0],box[1]))
        except ValueError: continue
        if best is None or o.cost<best.cost: best=o
    return best
def rays(q,uv,W,H):
    x,y,z,yaw,pit,rol,f=q; out=[]
    for u,v in uv:
        a,b=u-W/2,v-H/2; c,s=np.cos(-rol),np.sin(-rol); a,b=c*a-s*b,s*a+c*b; d=np.array([f,a,-b],float); cp,sp=np.cos(pit),np.sin(pit); fw,up=d[0]*cp-d[2]*sp,d[2]*cp+d[0]*sp; cy,sy=np.cos(yaw),np.sin(yaw); out.append([fw*sy+d[1]*cy,fw*cy-d[1]*sy,up])
    return np.array([x,y,z]),np.array(out)
def poses():
    lo=[270,150,8,1.5,-.6,-.1,520,6]; hi=[430,330,40,3.2,.2,.1,950,24]
    h=solve([((*E_,'b'),(345,166)),((*W_,'b'),(735,212)),((*E_,0),(350,262),(0,1)),((442,199,0),(75,252),(.4,.5))],960,540,(136,158),700,[(x,y,15,a,-.1,.02) for x in(330,345,365) for y in(200,215,240) for a in(2.,2.3,2.6)],(lo,hi))
    b=solve([((*E_,'b'),(548,240)),((*W_,'b'),(742,240)),((*E_,0),(548,306),(0,1))],960,554,(186,184),760,[(x,y,22,a,-.1,.0) for x in(290,305,330) for y in(260,280,310) for a in(2.2,2.5,2.8)],(lo,hi))
    f=solve([((*W_,'b'),(457.5,378)),((*E_,'b'),(535,379.5)),((*E_,0),(520,403),(0,1)),((488,58,0),(878,411),(1,1)),((362,146,0),(485,411),(.3,1))],960,637,(367,373),1330,[(x,y,15,a,.0,.0) for x in(-60,0,100) for y in(-130,-60,0) for a in(1.05,1.2)],([-250,-300,5,.7,-.3,-.05,800,6],[250,150,40,1.6,.3,.05,2200,24]))
    return dict(h=(h.x[:7],960,540,h),b=(b.x[:7],960,554,b),f=(f.x[:7],960,637,f))
if __name__=='__main__':
    for k,(q,W,H,o) in poses().items(): print(k,q.round(2),round(o.x[7],2),'cost',round(o.cost,1),o.fun.round(1))
