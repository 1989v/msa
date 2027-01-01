s=open('sights.py').read()
def r1(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
i=s.index("    def grow(m,c,r,p,d,l,rad,lv,last,mid,leaf):"); j=s.index("    for v,f in enumerate(FORM):",i)
s=s[:i]+'''    def grow(m,c,r,p,d,l,rad,lv,last,dome,leaf):   # a limb that forks again and again; past the skin of the dome (middle, half width, half height) it turns along it
        n=(5,4,3,2,1,1,1)[lv]; P_=[np.asarray(p,float)]; ds=np.array([dome[3],dome[3],dome[4]])
        for i in range(n): q=(P_[-1]-dome[:3])/ds; e=np.linalg.norm(q); d=unit(d+r.normal(size=3)*(.20,.22,.24,.24,.20,.2,.2)[lv]+[0,0,(.16,.10,.06,.03,0,0,0)[lv]]-(q/ds/np.linalg.norm(q/ds))*max(e-.86,0)*3.2); P_.append(P_[-1]+d*l/n)
        two=lv<last; r1=max(rad*(.74 if two else .5),.0055); branch(m,P_,np.linspace(rad,r1,n+1),(7,6,4,3,3,3,3)[lv],'bogwood',groove=.06 if lv<2 else 0.,seed=int(r.integers(1e6)),burl=1 if lv<1 else 0)
        if two:
            x=unit(np.cross(d,r.normal(size=3))); a=r.uniform(.28,.46); b=r.uniform(.42,.76); grow(m,c,r,P_[-1],d*np.cos(a)+x*np.sin(a),l*r.uniform(.74,.88),r1*.88,lv+1,last,dome,leaf); grow(m,c,r,P_[-1],d*np.cos(b)-x*np.sin(b),l*r.uniform(.66,.84),r1*r.uniform(.66,.80),lv+1,last,dome,leaf)
            for q in([P_[n//2]] if 0<lv<4 else [])+([P_[2]] if lv==1 else []): x=unit(np.cross(d,r.normal(size=3))); grow(m,c,r,q,d*.6+x*.8+[0,0,.15],l*.66,rad*.40,min(lv+2,last),last,dome,leaf)
        if lv>=last-1:
            for _ in range(leaf if lv==last else (leaf+1)//2): u=r.uniform(.1,1.)*n; j=min(int(u),n-1); q=P_[j]+(P_[j+1]-P_[j])*(u-j); e=unit(unit(P_[j+1]-P_[j])+r.normal(size=3)*.95); k=r.uniform(.11,.17)*(1 if last>4 else 2.0); spray(c,q+e*k*[1,1,.8],e,k,r,'sprig',.8)
'''+s[j:]
r1("z=f['top']*r.uniform(.74,.97); grow(m,c,r,at(z)+o*f['R']*.62,o*np.cos(el)+[0,0,np.sin(el)],r.uniform(1.75,2.25),r.uniform(.15,.20),0,5 if hi else 4,at(z)[:2],15 if hi else 5)","z=f['top']*r.uniform(.74,.97); grow(m,c,r,at(z)+o*f['R']*.62,o*np.cos(el)+[0,0,np.sin(el)],r.uniform(1.55,1.95),r.uniform(.14,.19),0,6 if hi else 4,dome,5 if hi else 6)")
r1("grow(m,c,r,P_[j],e,r.uniform(.9,1.3),.075-.004*j,2,5 if hi else 4,at(3)[:2],15 if hi else 5)","grow(m,c,r,P_[j],e,r.uniform(.8,1.1),.070-.004*j,2,6 if hi else 4,np.r_[P_[j]+[0,0,.6],2.,2.2],5 if hi else 6)")
r1("at=lambda z:np.r_[[np.interp(z,ax[:,2],ax[:,k]) for k in(0,1)],z]\n","at=lambda z:np.r_[[np.interp(z,ax[:,2],ax[:,k]) for k in(0,1)],z]; dome=np.r_[at(f['top'])[:2],f['top']+2.3,4.7,4.6]\n")
r1("k*np.array([.04,.30,.44,.58])","k*np.array([.03,.22,.34,.44])")
open('sights.py','w').write(s)
def ed(p,R):
    s=open(p).read()
    for a,b in R: assert s.count(a)==1,(p,s.count(a),a[:80]); s=s.replace(a,b)
    open(p,'w').write(s)
D='../../src/pages/place/tour3d/diorama/'
ed(D+'palette.ts',[("bogwood: [88, 74, 58]","bogwood: [84, 76, 59]")]); ed(D+'surface.glsl.ts',[("wet?vec3(124.,108.,88.)","wet?vec3(122.,111.,92.)")])
