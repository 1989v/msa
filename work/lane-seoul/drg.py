import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter
def coil(n=48,seed=1,square=True,cloud=30):
    """(n,n) heights 0..1 of a dragon winding among scrolled clouds, its head near the middle; u right and v up. square: fade at a square edge, else a round one"""
    R=np.random.default_rng(seed); u,v=np.meshgrid(np.linspace(-1,1,n),np.linspace(-1,1,n),indexing='ij'); px=2/n
    K=np.array([(.16,.10),(.36,.22),(.44,.46),(.24,.66),(-.08,.70),(-.40,.80),(-.72,.62),(-.70,.28),(-.46,.10),(-.50,-.16),(-.76,-.34),(-.66,-.66),(-.34,-.68),(-.16,-.42),(.10,-.30),(.34,-.44),(.40,-.74),(.68,-.74),(.76,-.42),(.70,-.10),(.80,.20),(.74,.52),(.62,.72)]); s_=np.linspace(0,len(K)-1,260); Q=np.stack([PchipInterpolator(range(len(K)),gaussian_filter(K[:,i],.35,mode='nearest'))(s_) for i in(0,1)],-1); f_=np.linspace(0,1,260); w=np.interp(f_,[0,.06,.30,.7,1],[.055,.075,.090,.062,.016]); w=np.maximum(w,px*1.05)
    D=np.hypot(u[...,None]-Q[:,0],v[...,None]-Q[:,1]); i=(D/w).argmin(-1); d=np.take_along_axis(D/w,i[...,None],-1)[...,0]; h=np.sqrt(np.clip(1-d**2,0,1))*(.86+.14*np.cos(i*1.35)); gap=(D-w).min(-1)
    e=np.gradient(Q,axis=0); e/=np.hypot(*e.T)[:,None]; m=np.c_[-e[:,1],e[:,0]]
    def L(p,q,r0,k): r0=max(r0,px*.75); a=np.subtract(q,p); f=np.clip(((u-p[0])*a[0]+(v-p[1])*a[1])/(a@a+1e-9),0,1); return np.sqrt(np.clip(1-((u-p[0]-a[0]*f)**2+(v-p[1]-a[1]*f)**2)/r0**2,0,1))*k
    P=[L(Q[k]+m[k]*w[k]*.8,Q[k]+m[k]*(w[k]+.055)-e[k]*.03,.014,.62) for k in range(16,240,6)]      # fins along the back
    c=np.array([.02,.04]); P+=[np.sqrt(np.clip(1-((u-c[0])/.15)**2-((v-c[1])/.115)**2,0,1)),L(c+[-.06,-.03],c+[-.22,-.05],.060,.95),L(c+[-.05,-.09],c+[-.17,-.13],.035,.75),L(c+[.05,.07],c+[.22,.23],.022,.9),L(c+[-.02,.09],c+[.08,.27],.022,.9),L(c+[-.18,.0],c+[-.34,.10],.012,.75),L(c+[-.34,.10],c+[-.30,.22],.012,.65),L(c+[-.18,-.08],c+[-.30,-.20],.012,.75)]+[L(c+[.08,-.02+.045*k],c+[.24,-.10+.07*k],.016,.7) for k in range(-1,3)]
    for k,g_ in((44,1),(92,-1),(150,1),(196,-1)):      # legs with spread claws
        p0=Q[k]; k1=p0+m[k]*g_*.13+e[k]*.07; q=k1+m[k]*g_*.10-e[k]*.09; P+=[L(p0,k1,.045,.9),L(k1,q,.034,.85)]+[L(q,q+.085*np.array([np.cos(a),np.sin(a)]),.015,.85) for a in np.arctan2(m[k,1]*g_,m[k,0]*g_)+np.array([-1.3,-.45,.35,1.1])]
    h=np.maximum.reduce([h]+P); busy=gaussian_filter((h>.05).astype(float),n*.012); C=[]; bg=np.zeros((n,n))
    for _ in range(cloud*40):      # curled clouds in the gaps
        if len(C)>=cloud: break
        p=R.uniform(-.93,.93,2); r0=R.uniform(.075,.125); a,b=(np.clip(((p+1)/2*(n-1)).round().astype(int),0,n-1)); 
        if gap[a,b]<r0*.55 or any(np.hypot(*(p-q))<(r0+r)*.86 for q,r in C) or busy[a,b]>.55: continue
        C.append((p,r0)); x,y=u-p[0],v-p[1]; q=np.hypot(x,y); t=np.arctan2(y,x*R.choice([-1,1])); turn=(q/r0*2-(t+np.pi)/(2*np.pi))%1; line=np.exp(-((turn-.5)/.20)**2)*(q<r0*1.04)*.50; tail=L(p+[-r0*1.7,-r0*.95],p+[r0*.6,-r0*.95],.016,.42); bg=np.maximum(bg,np.maximum(line,tail))
    h=np.where(h>.12,h,np.maximum(h,bg*np.clip((gap-.0)/.03,0,1)))
    k=np.minimum(1-np.abs(u),1-np.abs(v))/.05 if square else (1-np.hypot(u,v))/.05; return h*np.clip(k,0,1)
if __name__=='__main__':
    import os
    from PIL import Image
    I=[Image.fromarray((np.flipud(coil(n,s,q).T)*255).astype(np.uint8)).resize((600,600),0 if n<80 else 3) for n,s,q in((240,4,False),(110,4,False),(56,3,True),(38,3,True))]; o=Image.new('L',(2400,600)); [o.paste(i,(600*k,0)) for k,i in enumerate(I)]; o.save(os.environ['S']+'/ck.jpg')
