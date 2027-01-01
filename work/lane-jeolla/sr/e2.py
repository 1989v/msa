p='seorak.py'; s=open(p).read(); a=s.index("def wall(S,rel"); b=s.index("def peaks(S,rel,spec)")
new='''def pillars(C,box,cell,k=3.,foot=None):
    """field of many leaning pillars of rock grown together. C: [x, y, top, half width along, half width across, turn in radians, widening for every metre down, lean x, lean y] (lean: how far the foot walks away for every metre down)"""
    lo,hi=box; n=np.ceil((hi-lo)/cell).astype(int)+1; ax=[lo[i]+np.arange(n[i])*cell for i in range(3)]; F=np.full(n,40.,np.float32)
    for x,y,top,a,b,t,w,lx,ly in C:
        z0=lo[2] if foot is None else foot(x,y); d=top-z0; r=max(a,b)+w*d+7; q=[(min(x,x+lx*d)-r,max(x,x+lx*d)+r),(min(y,y+ly*d)-r,max(y,y+ly*d)+r),(z0,top+7)]; sl=tuple(slice(max(0,int((q[i][0]-lo[i])/cell)),max(0,int((q[i][1]-lo[i])/cell)+2)) for i in range(3)); X,Y,Z=np.meshgrid(*[ax[i][sl[i]] for i in range(3)],indexing='ij',sparse=True)
        if not X.size or not Y.size or not Z.size: continue
        g=np.clip(top-Z,0,None); U,V=X-x-lx*g,Y-y-ly*g; u,v=U*np.cos(t)+V*np.sin(t),-U*np.sin(t)+V*np.cos(t); A,B=a+w*g,b+w*g; e=(((np.abs(u)/A)**2.6+(np.abs(v)/B)**2.6)**(1/2.6)-1)*np.minimum(A,B)*.96; h=(Z-top)*.9; m=np.clip(7.-np.abs(e-h),0,7.); f=np.maximum(e,h)+m*m/28.
        G_=F[sl]; m=np.clip(k-np.abs(G_-f),0,k); F[sl]=np.minimum(G_,f)-m*m/(4*k)
    return F,ax
def _rough(F,ax,G,cell,far):
    """breaks the faces of a field near its surface; far(points): how deep a point lies under the land"""
    ix=np.argwhere(np.abs(F)<cell*2.2); p=np.c_[ax[0][ix[:,0]],ax[1][ix[:,1]],ax[2][ix[:,2]]]; p=p.astype(float); i=tuple(ix.T); F[i]+=(1.5*G(8,p,(13,13,26))+1.3*G(9,p,(34,34,9))+1.9*np.exp(-(G(6,p+np.c_[.15*p[:,2],0*p[:,0],0*p[:,0]],(26,26,170))/.14)**2)).astype(np.float32); return F
def wall(S,rel,crest,ranks=((0.,0,7,1.),(20.,10,42,.9),(38.,45,110,.75),(-20.,4,40,.8),(-42.,30,90,.5)),cell=5.5,seed=3,name='peakn',mat='scarp',tone=0.,foot=26.,wide=(8.,15.),thick=(11.,18.),step=15.):
    """long granite wall on a ridge, made of pillars standing shoulder to shoulder in ranks. crest: [x, y, height of the skyline], walked with the steep face on the left; ranks: [metres out from the crest towards the steep face, least and most height below the skyline, share of pillars that exist]"""
    C=A_(crest); L=np.r_[0,np.cumsum(np.hypot(*np.diff(C[:,:2],axis=0).T))]; s_=np.arange(0,L[-1],5.); q=gaussian_filter(np.c_[np.interp(s_,L,C[:,0]),np.interp(s_,L,C[:,1])],(4,0),mode='nearest'); d=np.gradient(q,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n_=np.c_[-d[:,1],d[:,0]]; G=Grain(seed); r=np.random.default_rng(seed); land=lambda x,y:float(rel.raw(A_([x]),A_([y]))[0]-rel.z0); P=[]
    for out,a,b,share in ranks:
        u=r.uniform(0,step)
        while u<L[-1]:
            i=min(int(u/5),len(q)-1); w=r.uniform(*wide)*(1.25 if out else 1.); o=out+r.uniform(-6,6); x,y=q[i]+n_[i]*o; top=np.interp(u,L,C[:,2])-r.uniform(a,b)*(1 if out else r.random()); z=land(x,y)
            if r.random()<share and top>z+14: l=(.10 if out>=0 else -.22)*n_[i]; P.append([x,y,top,w,r.uniform(*thick),np.arctan2(*d[i][::-1])+r.normal(0,.22),r.uniform(.015,.05),*l])
            u+=step*r.uniform(.65,1.35)
    P=A_(P); lo=np.r_[P[:,:2].min(0)-110,min(land(x,y) for x,y in P[:,:2])-60]; hi=np.r_[P[:,:2].max(0)+110,P[:,2].max()+12]; F,ax=pillars(P,(lo,hi),cell,foot=lambda x,y:land(x,y)-70); hz=lambda V:rel.raw(V[:,0],V[:,1])-rel.z0; F=_rough(F,ax,G,cell,hz)
    def shade(V,N): return np.c_[np.clip(S01(N[:,2],.62,.92)*(.50+.5*G(12,V,(40,40,40)))+.5*S01(foot-(V[:,2]-hz(V)),0,foot),0,1),np.full(len(V),tone)]
    return _shell(S,name,mat,F,lo,cell,lambda V:V[:,2]>hz(V)-40,shade)
def crags(S,rel,box,patches,towers=(),gap=17.,cell=6.5,seed=5,name='peaks',mat='scarp',tone=1.,high=(3.,20.)):
    """bare rock that breaks out of wooded slopes: pillars and buttresses rooted in the measured land. box: x0, x1, y0, y1; patches: [x, y, half width, half depth, turn, strength]; towers: [x, y, height above the land, half width along, across, turn]; high: height of the pillars above the land, the steeper the slope the higher"""
    G=Grain(seed); r=np.random.default_rng(seed); n=int((box[1]-box[0])*(box[3]-box[2])/gap**2*2.2); x,y=r.uniform(box[0],box[1],n),r.uniform(box[2],box[3],n); M=np.zeros(n); raw=lambda x,y:rel.raw(x,y)-rel.z0
    for a,b,w,h,t,k in patches: t=np.radians(t); u,v=(x-a)*np.cos(t)+(y-b)*np.sin(t),-(x-a)*np.sin(t)+(y-b)*np.cos(t); M=np.maximum(M,k*np.clip(1.7-1.15*np.hypot(u/w,v/h),0,1))
    z=raw(x,y); e=14.; gx,gy=(raw(x+e,y)-raw(x-e,y))/(2*e),(raw(x,y+e)-raw(x,y-e))/(2*e); st=np.hypot(gx,gy); P2=np.c_[x,y,0*x]; M=M*np.clip(.35+.75*st,0,1.15)+.20*G(1,P2,(70,70,1))*(M>.02); keep=[]
    for i in np.argsort(-M):
        if M[i]<.34: break
        if all((x[i]-x[j])**2+(y[i]-y[j])**2>(gap*.78)**2 for j in keep[-900:]): keep.append(i)
    P=[[x[i],y[i],z[i]+high[0]+(high[1]-high[0])*np.clip(M[i],0,1)*r.random()**1.4*min(1.4,.5+st[i]),r.uniform(7,14),r.uniform(6,11),np.arctan2(gy[i],gx[i])+np.pi/2+r.normal(0,.35),r.uniform(.05,.14),-gx[i]/(st[i]+.01)*.14,-gy[i]/(st[i]+.01)*.14] for i in keep]
    P+=[[a,b,float(raw(A_([a]),A_([b]))[0])+h,w,d,np.radians(t),.09,0,0] for a,b,h,w,d,t in towers]; P=A_(P); hz=lambda V:raw(V[:,0],V[:,1]); lo=A_([box[0]-40,box[2]-40,P[:,2].min()-70]); hi=A_([box[1]+40,box[3]+40,P[:,2].max()+12]); F,ax=pillars(P,(lo,hi),cell,foot=lambda a,b:float(raw(A_([a]),A_([b]))[0])-45); F=_rough(F,ax,G,cell,hz)
    def shade(V,N): return np.c_[np.clip(S01(N[:,2],.40,.78)*(.80+.40*G(12,V,(26,26,26)))+.35*S01(12-(V[:,2]-hz(V)),0,12),0,1),np.full(len(V),tone)]
    return _shell(S,name,mat,F,lo,cell,lambda V:V[:,2]>hz(V)-16,shade)
'''
s=s[:a]+new+s[b:]; open(p,'w').write(s)
import os; p=os.environ['S']+'/sr/site.py'; s=open(p).read(); a=s.index("cell=7.,towers="); b=s.index("]",s.index("[-262",a))+2
s=s[:a]+"towers=[[36,-1158,46,15,12,20],[54,-1150,30,12,10,0],[18,-1166,26,13,11,40],[92,-1163,20,14,12,0],[-195,-1160,24,10,9,0],[-262,-1155,22,9,9,30],[-300,-1120,20,16,12,0]]"+s[b:]; open(p,'w').write(s)
