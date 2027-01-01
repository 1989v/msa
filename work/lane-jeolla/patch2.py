p='~/IdeaProjects/msa-diorama-jeolla/portal-fe/scripts/diorama/yeosuexpo.py'; s=open(p).read(); n0=len(s)
def sub(a,b,c=1):
    global s
    assert s.count(a)>=1,a[:60]; s=s.replace(a,b) if c==0 else s.replace(a,b,c)
# blades a shade below pure white
i=s.index('def gableribs('); j=s.index('\ndef blister('); s=s[:i]+s[i:j].replace("I['cleanwhite'],smooth=False,rnd=.5","I['shellwhite'],smooth=False,rnd=.5")+s[j:]
# the great cone spreads towards its top; pale warm concrete
sub("t=(6.,-15,17.8,17.3)","t=(6.,-15,20.8,20.)"); sub("t=(4.,13,7.8,7.6)","t=(4.,13,9.2,8.8)"); sub("t=(15.,-43,9.6,8.1)","t=(15.,-43,11.4,10.2)"); sub("t=(2.,-57,10.2,7.7)","t=(2.,-57,11.6,9.4)")
i=s.index('def seacones('); j=s.index('\ndef onewave_('); s=s[:i]+s[i:j].replace("'tideconcrete'","'conestone'")+s[j:]
# canopies of the street: a tall fold at every pair of posts
a=s.index('def tentrow('); b=s.index('\ndef bigsail('); s=s[:a]+'''def tentrow(path,w=6.,bay=6.4,h=4.2):
    """row of white pointed canopies along a walk, each bay drawn up to a point between four thin posts, with a hanging hem. path in place axes"""
    def make(S,g,fine):
        C,D,N=_along(path,bay); Q=(C[1:]+C[:-1])/2; k=6 if fine else 4; u=np.linspace(-1,1,k*2-1)
        for c,d,n in zip(Q,D[:-1],N[:-1]):
            at=lambda x,y,z:np.r_[c+d*x*bay/2*.985+n*y*w/2*(1-.09*(1-x*x)),z]; lip=lambda x,y:h-1.-.42*(1-(x if abs(x)<abs(y) else y)**2)*-1.*.55
            G=np.array([[at(x,y,lip(x,y)+2.9*(1-max(abs(x),abs(y)))**1.75+.25*(1-max(abs(x),abs(y)))) for y in u] for x in u]); grid(g,G,I['milkroof'],smooth=True,rnd=.5,flip=True)
            for e in (G[0],G[-1],G[:,0],G[:,-1]): tube(g,e,.045,'cleanwhite',3)
            for x,y in((-1,-1),(1,-1),(1,1),(-1,1)): q=at(x*.96,y*.96,0.); rod(g,q,q+[0,0,h-.95],.08,'cleanwhite',5 if fine else 3)
            top=at(0,0,h+2.1); rod(g,top-[0,0,.35],top+[0,0,.55],.07,'satinsteel',4)
            if fine: [tube(g,[G[i,i2] for i,i2 in zip(range(k-1,-1 if sx<0 else 2*k-1,sx),range(k-1,-1 if sy<0 else 2*k-1,sy))],.03,'satinsteel',3) for sx in(-1,1) for sy in(-1,1)]
    F,N_=both(make); return F,N_,[]
def expolamps(at,benches=(),h=9.):
    """tall dark street lamps with stepped heads, and plain benches. at, benches: x, y, heading in degrees"""
    def make(S,g,fine):
        m=M(); e=6 if fine else 4; rod(m,(0,0,0),(0,0,h),.085,'postdark',e); rod(m,(0,0,0),(0,0,.9),.15,'postdark',e)
        for z,l,s in((h-.15,1.5,1),(h-1.1,1.1,-1),(h-2.0,.8,1)): rod(m,(0,0,z-.25),(s*l,0,z),.05,'postdark',4); box(m,(s*(l-.05),0,z+.02),(.72,.26,.10),0,I['postdark'],.5); box(m,(s*(l-.05),0,z-.045),(.62,.20,.03),0,I['cleanwhite'],.9)
        S.lib['expolamp']=('m',m); S.put('expolamp',[T((x,y,0),rz=np.radians(a)) for x,y,a in at])
        if benches:
            b=M(); [box(b,(0,y,.45),(2.2,.11,.05),0,I['deckwood'],.5) for y in(-.20,-.06,.08,.22)]; [box(b,(x,0,.21),(.10,.48,.42),0,I['concrete'],.5) for x in(-.8,.8)]; S.lib['expobench']=('m',b); S.put('expobench',[T((x,y,0),rz=np.radians(a)) for x,y,a in benches])
        rod(g,(*at[0][:2],0),(*at[0][:2],.12),.22,'postdark',6)
    F,N=both(make); return F,N,[]
'''.rstrip('\n')+s[b:]
sub('MAKE=dict(','MAKE=dict(expolamps=expolamps,')
open(p,'w').write(s); print(n0,len(s)); 
