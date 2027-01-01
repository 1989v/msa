s=open('square.py').read()
a=s.index("DRG=np.array("); b=s.index("\n",a)
s=s[:a]+"DRG=np.array([(.10,.05),(.33,.08),(.50,.32),(.35,.60),(.02,.58),(-.24,.72),(-.57,.62),(-.67,.32),(-.45,.13),(-.42,-.09),(-.66,-.22),(-.76,-.50),(-.50,-.68),(-.25,-.48),(-.10,-.25),(.15,-.22),(.27,-.45),(.10,-.72),(.35,-.85),(.60,-.65),(.56,-.32),(.74,-.06),(.80,.24),(.68,.50),(.76,.74)])"+s[b:]
s=s.replace("w=np.interp(f,[0,.06,.30,.7,1],[.055,.078,.092,.066,.014])*k","w=np.interp(f,[0,.05,.28,.7,1],[.050,.062,.074,.056,.014])*k")
s=s.replace("line(Q,w/k,np.interp(f,[0,.8,1],[1,.85,.4])*(1-.16*(np.arange(n)%2)),5)","line(Q,w/k*(1-.10*(np.arange(n)%2)),np.interp(f,[0,.8,1],[1,.85,.4])*(1-.26*(np.arange(n)%2)),5)").replace("n=int(96*fine)","n=int(128*fine)")
a=s.index("    C=[]\n    for _ in range(3000):"); b=s.index("    return m\ndef relief(",a)
s=s[:a]+'''    C=[]; full=lambda p:min([np.min(np.hypot(*(Q-p).T)-w),np.hypot(*(p-c+[.12*g*k,0]))-.17*k,(a-abs(p[0])),(b-abs(p[1]))]+[np.hypot(*(p-q))-r for q,r in C])
    for r1,r0,num in((.135,.085,clouds),(.085,.048,clouds)):      # curled clouds and small flames in the gaps
        for _ in range(500):
            if num<=0: break
            p=R.uniform(-.95,.95,2)*[a,b]; r=full(p)
            if r<r0*k: continue
            r=min(r,r1*k); C.append((p,r)); num-=1; d=R.choice([-1,1])
            if r0>.06: t=np.linspace(0,1,max(8,int(13*fine))); u=-np.pi/2+d*t*3.2*np.pi; q=p+np.c_[np.cos(u),np.sin(u)]*(r*.92*(1-.84*t))[:,None]; q=np.r_[[p+[-d*r*1.5,-r*.86]],q]; line(q,np.r_[.004,np.full(len(t),.020)],np.r_[.2,np.interp(t,[0,1],[.6,.85])])
            else: u=R.uniform(-.5,.5)+(0 if d>0 else np.pi); e1=np.array([np.cos(u),np.sin(u)]); e2=np.array([-e1[1],e1[0]]); line([p-e1*r*1.1,p-e1*r*.4+e2*r*.45,p+e1*r*.3+e2*r*.1,p+e1*r*1.1+e2*r*.5],[.004,.022,.020,.004],[.3,.75,.7,.3])
'''+s[b:]
# misses of the skin
s=s.replace("t=T_[i-1]+(T_[i]-T_[i-1])*np.clip(d0/(d0-d1+1e-9),0,1); return b+n*(t+h)[...,None]","t=T_[i-1]+(T_[i]-T_[i-1])*np.clip(d0/(d0-d1+1e-9),0,1); t=np.where((D<0).any(-1)&(D[...,0]>0),t,np.nan); return b+n*(t+h)[...,None]")
s=s.replace("    Q=W(X[...,0],X[...,1],h[:,None]*(1-s**2)**.6-.012*(np.abs(s)>.99)); a=np.cross(","    Q=W(X[...,0],X[...,1],h[:,None]*(1-s**2)**.6-.012*(np.abs(s)>.99)); far=np.linalg.norm(np.diff(Q,axis=1),axis=-1).max(-1)>2.6*w*2/(n-1)+.03; bad=np.isnan(Q).any((1,2))|far; cut=np.r_[-1,np.nonzero(bad)[0],len(P)]\n    if bad.any(): [ridge(m,W,P[i+1:j],w[i+1:j],h[i+1:j],mat,n) for i,j in zip(cut[:-1],cut[1:]) if j-i>2]; return\n    a=np.cross(")
s=s.replace("w,h=np.broadcast_to(np.asarray(w,float),len(P)),np.broadcast_to(np.asarray(h,float),len(P)); e=np.gradient(P,axis=0)","w,h=np.broadcast_to(np.asarray(w,float),len(P)),np.broadcast_to(np.asarray(h,float),len(P)); e=np.gradient(P,axis=0)")
s=s.replace(".60,.56,.034,mat,4,16,1.5)",".62,.58,.036,mat,4,22,1.5)").replace(".42,.40,.030,mat,5 if q>0 else 6,8,.9)",".42,.40,.030,mat,5 if q>0 else 6,10,.9)")
# a softer face when it smiles
s=s.replace("E((q*.50,.20,-.40),(.34+.05*smile,.28+.05*smile,.30))","E((q*(.50-.02*smile),.20+.05*smile,-.40-.04*smile),(.34+.05*smile,.28+.05*smile,.30+.04*smile),k+smile*.10)")
s=s.replace("(x+q*d*r,y+e*r,z+f*r),g*r,o*r,.05*r)","(x+q*d*r,y+e*r,z+f*r+.05*smile*r),g*r*(1-.35*smile),o*r*(1-.35*smile),(.05+.05*smile)*r)")
s=s.replace("(x,y-(.36-.03*smile)*r,z-(.36-.03*smile)*r),.085*r,.13*r,.08*r)","(x,y-(.36-.06*smile)*r,z-(.36-.03*smile)*r),(.085+.02*smile)*r,(.13+.03*smile)*r,(.08+.06*smile)*r)").replace("[E((q*.13,-.26,-.42),(.10,.12,.08),.04) for q in(-1,1)]","[E((q*(.13+.05*smile),-.26+.05*smile,-.42),(.10+.02*smile,.12,.08+.015*smile),.04) for q in(-1,1)]")
s=s.replace("    if beard: E((0,.10,-1.22)","    if smile: [(E((q*.40,-.12,-.005),(.20,.16,.062),.015,True),E((q*.40,.12,-.005),(.185,.185,.10),.008),E((q*.385,-.075,-.005),(.05,.035,.05),.01,True)) for q in(-1,1)]\n    if beard: E((0,.10,-1.22)")
open('square.py','w').write(s)
