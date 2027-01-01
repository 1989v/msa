import numpy as np,os,re
S=os.path.expanduser('~/.cache/msa-diorama/lane-gyeongju'); K=np.load(S+'/mg/sw_K.npy'); ks=','.join('(%g,%g,%g)'%tuple(p) for p in K)
s=open('sights.py').read(); i=s.index('def spacewalk('); j=s.index('def coaster(')
new='''def spacewalk(posts,steps=717,ease=35.):
    """steel stair that runs over one bent tube in a closed course: a wide bend, a coil, an upright loop that nobody can walk and two more bends, on round posts. Middle of the tube in metres over the lawn, read by eye from photographs from above and from the lawn, not surveyed.
    posts: [x, y, ground, stayed with cables]. `ease`: steepest slope (degrees) at which the treads still lie level"""
    from scipy.interpolate import CubicSpline
    S=H.Scene(); g=S.g('b'); K=np.array([__K__],float); A=np.r_[K,K[:1]]; f=CubicSpline(np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))],A,bc_type='periodic'); t=np.linspace(0,f.x[-1],6000); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(f(t),axis=0),axis=1))]; n=steps; t=np.interp(np.arange(n)/n*l[-1],l,t); C=f(t); d=f(t,1); d/=np.linalg.norm(d,axis=1)[:,None]; e=l[-1]/n
    a,b=(int(np.argmin(np.linalg.norm(C-K[k],axis=1))) for k in(34,42)); m=K[35:42].mean(0)*[1,1,0]+[0,0,17.]; k=np.arange(n); w=np.clip((k-a+9)/14,0,1)*np.clip((b+9-k)/14,0,1); w=(w*w*(3-2*w))[:,None]; q=m-C; V=UP*(1-w)+q/np.linalg.norm(q,axis=1)[:,None]*w; V-=d*(V*d).sum(1)[:,None]; V=gaussian_filter1d(V,2.,axis=0,mode='wrap'); V-=d*(V*d).sum(1)[:,None]; V/=np.linalg.norm(V,axis=1)[:,None]; B=np.cross(d,V)
    def pipe(P_,U,W,r,seg,mat,close=True,skip=None):   # round bar along P_ with the cross axes U, W
        c=np.arange(seg)/seg*2*np.pi; N_=len(P_); Q=P_[:,None]+U[:,None]*(np.cos(c)*r)[None,:,None]+W[:,None]*(np.sin(c)*r)[None,:,None]; L=np.arange(N_)*e; F=[];uv=[]
        for i in range(N_ if close else N_-1):
            if skip is not None and skip[i]: continue
            o=(i+1)%N_
            for j in range(seg): h=(j+1)%seg; F.append([i*seg+j,o*seg+j,o*seg+h,i*seg+h]); uv.append([(L[i],j*.1),(L[i]+e,j*.1),(L[i]+e,j*.1+.1),(L[i],j*.1+.1)])
        g.add(Q.reshape(-1,3),F,uv,I[mat],.5,True)
    pipe(C,V,B,.2025,14,'zincsteel'); T_=C+V*.46; hw=.64   # the treads stand on brackets over the tube
    foot=np.array([(1.7,9.6,0),(5.25,9.4,1.),(9.,10.2,2.75),(12.65,11.5,4.5),(16.2,13.1,6.3),(19.0,14.2,7.86)]); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(foot[:,:2],axis=0),axis=1))]; ga=CubicSpline(u,foot); land=np.linalg.norm(C[:,:2]-foot[-1,:2],axis=1)<1.25
    step=M()   # one tread: a grating in a frame, on a folded plate that closes round the tube
    step.add([(-.215,-hw,0),(.215,-hw,0),(.215,hw,0),(-.215,hw,0)],[[0,1,2,3]],[[(0,0),(.43,0),(.43,2*hw),(0,2*hw)]],I['stepgrate'],.5); step.add([(-.215,-hw,-.005),(.215,-hw,-.005),(.215,hw,-.005),(-.215,hw,-.005)],[[3,2,1,0]],[[(0,2*hw),(.43,2*hw),(.43,0),(0,0)]],I['stepgrate'],.5)
    for x in(-.215,.215): plain_box(step,(x,0,-.02),(.012,2*hw,.055),I['zincsteel'],.5,0,None)
    for y in(-hw,hw): plain_box(step,(0,y,-.02),(.43,.012,.055),I['zincsteel'],.5,0,None)
    for x,y in((-.15,.0),(.15,.0)): v=np.array([(x,-hw+.03,-.04),(x,hw-.03,-.04),(x*.9,.17,-.40),(x*.9,-.17,-.40)]); step.add(np.r_[v-[.004,0,0],v+[.004,0,0]],[[0,3,2,1],[4,5,6,7]],[v[[0,3,2,1]][:,1:],v[:,1:]],I['zincsteel'],.5)
    for y in(-1,1): v=np.array([(-.15,y*(hw-.03),-.04),(.15,y*(hw-.03),-.04),(.135,y*.17,-.40),(-.135,y*.17,-.40)]); step.add(np.r_[v,v],[[0,1,2,3],[7,6,5,4]],[v[:,[0,2]],v[::-1][:,[0,2]]],I['zincsteel'],.5)
    S.lib['skystep']=('m',step); c=np.arcsin(np.clip(d[:,2],-1,1)); c=np.clip(c,-np.radians(ease),np.radians(ease))[:,None]; X=d*np.cos(c)-V*np.sin(c); Z=V*np.cos(c)+d*np.sin(c); S.put('skystep',[frame(T_[i],X[i],np.cross(Z[i],X[i]),Z[i]) for i in range(n)])
    pick=M()   # three thin bars of the railing
    for i in(-1,0,1): lathe(pick,[(.0075,.07),(.0075,1.03)],3,I['zincsteel'],c=(i*e/3,0,0),cap=False)
    post=M(); plain_box(post,(0,0,.52),(.075,.014,1.36),I['zincsteel'],.5,0,None); S.lib['skypick']=('m',pick); S.lib['skypost']=('m',post)
    for y in(-1,1):   # y=1 is the left side of the walk
        E=T_-B*y*hw; gap=land if y==1 else np.zeros(n,bool); S.put('skypick',[frame(E[i],d[i],-B[i],V[i]) for i in range(n) if not gap[i]]); S.put('skypost',[frame((E[i]+E[(i+1)%n])/2,d[i],-B[i],V[i]) for i in range(0,n-1,3) if not gap[i]])
        for z,r,s_ in((1.20,.024,6),(1.03,.011,3),(.07,.011,3)): pipe(E+V*z,V,B,r,s_,'zincsteel',skip=gap)
    pipe(T_+B*(hw-.045)+V*.93,V,B,.015,4,'ledline')
    # access stair between two curved steel plates
    m=46; L_=np.linspace(0,u[-1],m); P_=ga(L_); h=ga(L_,1)*[1,1,0]; h/=np.linalg.norm(h,axis=1)[:,None]; N=np.c_[-h[:,1],h[:,0],np.zeros(m)]; w=np.interp(L_,[0,3,u[-1]],[1.12,.92,.86])[:,None]
    for i in range(1,m): plain_box(g,(0,0,-.02),(.42,2*w[i,0],.035),I['zincsteel'],.5,0,frame(P_[i],h[i],N[i],UP))
    for y in(-1,1):
        E=P_+N*w*y; lo=E-UP*np.interp(L_,[0,1.2,u[-1]],[.10,.42,.42])[:,None]; hi=E+UP*.10
        for o in(-.012,.012): face(g,np.stack([lo+N*o,hi+N*o],1),'zincsteel',N[0]*np.sign(o),smooth=True)
        face(g,np.stack([hi-N*.012,hi+N*.012],1),'zincsteel'); face(g,np.stack([lo-N*.012,lo+N*.012],1),'zincsteel',-UP); D=np.gradient(E,axis=0); D/=np.linalg.norm(D,axis=1)[:,None]; O=np.cross(D,N); O*=np.sign(O[:,2])[:,None]
        for z,r,s_ in((1.15,.024,6),(1.0,.011,3),(.14,.011,3)): pipe(E+UP*z,O,N,r,s_,'zincsteel',close=False)
        [rod(g,E[i]+UP*.1,E[i]+UP*1.15,.022,'zincsteel',4) for i in range(0,m,3)]; [rod(g,E[i]*(1-k)+E[i+1]*k+UP*.14,E[i]*(1-k)+E[i+1]*k+UP*1.,.0075,'zincsteel',3) for i in range(m-1) for k in(0,.33,.67)]
    ax=np.array([.6,-.8,0.])
    for x,y,z,stay in posts:   # round posts with a collar under the tube, on concrete feet
        i=np.where(V[:,2]>.5,np.hypot(C[:,0]-x,C[:,1]-y),99.); near=np.flatnonzero(i<i.min()+.35); i=near[np.argmin(C[near,2])]; x,y=C[i,:2]; h=C[i,2]-.16; lathe(g,[(.205,z-.4),(.205,h-.62)],14,I['zincsteel'],c=(x,y,0),cap=False); lathe(g,[(.205,h-.62),(.245,h-.62),(.245,h-.56),(.19,h-.56),(.19,h)],14,I['zincsteel'],c=(x,y,0),cap=False); box(g,(x,y,z+.02),(1.3,1.3,.66),.03,I['concrete'])
        if stay:
            for q in(-1,1): p=np.array([x,y,h-.9]); r=np.array([x,y,z])+ax*q*(4.6 if q*stay>0 else 2.4); rod(g,p,r+UP*.25,.016,'blackmetal',4); rod(g,r-UP*.2,r+UP*.3,.05,'zincsteel',6)
    return S,None,[]
'''
new=new.replace('__K__',ks); open('sights.py','w').write(s[:i]+new+s[j:])
