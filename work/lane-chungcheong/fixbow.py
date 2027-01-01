import re
t=open('works.py').read(); L=t.split('\n')
i=next(k for k,l in enumerate(L) if l.startswith('def sod(')); j=next(k for k in range(i+1,len(L)) if L[k].startswith('def ')); del L[i:j]
t='\n'.join(L).replace('sod=sod,','')
end=lambda a:a+1+re.search(r'\n(?=\S)',t[a+1:]).start()
i=t.index('def brick_bow('); j=t.index('\n    P=np.r_[f[::12],np.array(back,float)]',i)
new='''ease_=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
def brick_bow(**k): return _bow(True,**k),_bow(False,**k),[]
def _bow(lite,line,back,h=4.6,door=(1.4,4.6),dome=None,seed=5,sign='',sign_at=14.):
    """low hall behind a bowed wall of dark brick: one brick in two is left out of every other course and the one beside it stands forward. A metal parapet and a railed terrace on top. line: points along the front, seen from outside left to right; back: points that close the terrace; door: from and to along the front; dome: [x, y, radius, height] timber lattice with climbers; sign: raised letters"""
    from scipy.interpolate import splprep,splev
    from sights import tuft
    from prison import letters
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); q=np.array(line,float); c,_=splprep(q.T,s=0); f=np.array(splev(np.linspace(0,1,600),c)).T; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(f,axis=0),axis=1))]; L=d[-1]; at=lambda s:np.array([np.interp(s,d,f[:,0]),np.interp(s,d,f[:,1])]); n=int(L/1.2); e=np.r_[0,door[0],door[1],np.linspace(door[1],L,n)[1:]]
    def on(s): A,B=at(max(0,s-.3)),at(min(L,s+.3)); t=(B-A)/np.linalg.norm(B-A); return frame((*at(s),0),(*t,0),(-t[1],t[0],0),(0,0,1.))   # local: x along the wall, front -y
    def face(a,b,z0,z1,o,m): A,B=at(a),at(b); t=(B-A)/np.linalg.norm(B-A); w_=np.array([t[1],-t[0]])*o; g.add(np.array([(*(A+w_),z0),(*(B+w_),z0),(*(B+w_),z1),(*(A+w_),z1)]),[[0,1,2,3]],[[(a,z0),(b,z0),(b,z1),(a,z1)]],I[m],.5)
    for a,b in zip(e[:-1],e[1:]):
        if a==door[0]: face(a,b,2.9,h,0,'charbrick'); face(a,b,-.4,2.9,-1.6,'dark'); face(a,b,2.75,2.9,.02,'blackmetal'); A,B=at(a),at(b); [box(g,(*(p+(at(b)-at(a))/np.linalg.norm(at(b)-at(a))*.06*s),1.3),(.12,.5,3.2),0,I['blackmetal']) for p,s in((A,1),(B,-1))]
        else: face(a,b,-.8,h,0,'charbrick')
        face(a,b,h-.55,h+.12,.10,'blackmetal'); face(a,b,-.8,.12,.05,'oldgranite')
    bx,bz=.235,.072; X,Y,Q=[],[],[]
    for k,row in enumerate(range(8,int((h-.75)/bz),2)):   # the gaps thin out upward and toward the ends
        for i in range(k%2+2,int(L/bx)-3,2):
            s,z=(i+.5)*bx,(row+.5)*bz
            if door[0]-.35<s<door[1]+.35 and z<3.15 or r.random()>1.02-.62*ease_((z-2.2)/(h-3.))*(.6+.4*np.sin(s*.45+z)) or sign and abs(s-sign_at)<len(sign)*.31+.1 and abs(z-h+1.45)<.42: continue
            if lite: (i//2+k)%2 or face(s-.10,s+.10,z-.032,z+.032,.006,'dark')
            else: X.append(on(s)@T((0,-.005,z))); (Q if r.random()<.10*(1+np.sin(z*5.)) else Y).append(on(s+bx)@T((0,0,z)))
    if not lite:
        m=M(); m.add(np.array([(-.106,0,-.031),(.106,0,-.031),(.106,0,.031),(-.106,0,.031)]),[[0,1,2,3]],None,I['dark'],.5); S.lib['gap']=('m',m); S.put('gap',X)
        for k_,mat,P_ in(('header','charbrick',Y),('header2','brownbrick',Q)): m=M(); box(m,(0,-.02,0),(.222,.056,.064),0,I[mat],.5); S.lib[k_]=('m',m); S.put(k_,P_)
    if sign: letters(g,on(sign_at),sign,lambda i:((i-(len(sign)-1)/2)*.60,h-1.45,0),.50,-.07,'yellow',.13)
    for s in np.arange(door[1]+1.2,L-3,4.4):
        z=.95+.5*r.random(); n_=int(r.integers(9,15)); [box(g,(0,-.12,z),(.23,.2,.13),0,I['white'],T=on(s+j*.23)) for j in range(n_)]
        if not lite: [tuft(g,(on(s+j*.23+.1)@np.array([0,-.16,z-.10-.12*r.random(),1]))[:3],.07,'leaf2' if r.random()<.7 else 'bloomp',r) for j in range(n_)]'''
t=t[:i]+new+t[j:]
a=t.index('def _bow('); b=end(a); body=t[a:b]; assert body.count('return S,None,[]')==1,body[-200:]; t=t[:a]+body.replace('return S,None,[]','return S')+t[b:]
t=t.replace("def cut_entry(w=4.2,h=3.5,l=9.,n=8,step=.95,flare=0.,arch=True):","def cut_entry(w=4.2,h=3.5,l=9.,n=8,step=.95,flare=0.,arch=True,sign='',wall='granite'):")
i=t.index('def cut_entry('); j=end(i); b=t[i:j]; b=b.replace("0,I['granite'],r.random(),jit=.012)","0,I[wall],r.random(),jit=.012)").replace("h+1.1,h+1.42,'granite','granite')","h+1.1,h+1.42,wall,wall)")
n=b.replace("    box(g,(0,1.55,h/2),(w,.1,h+1),0,I['dark'])","    if sign:\n        from prison import letters\n        k=(w-.5)/len(sign); letters(g,np.eye(4),sign,lambda i:((i-(len(sign)-1)/2)*k,h+.55,0),k*.80,-.18,'edgewhite',.13)\n    box(g,(0,1.55,h/2),(w,.1,h+1),0,I['dark'])",1); assert n!=b
t=t[:i]+n+t[j:]; open('works.py','w').write(t)
u=open('landmarks.py').read(); k="import clinic; MAKE.update(clinic.MAKE)\n"; assert u.count(k)==1; open('landmarks.py','w').write(u.replace(k,k+"import mounds; MAKE.update(mounds.MAKE)\n"))
