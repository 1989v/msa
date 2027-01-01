s=open('sights.py').read()
def r1(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r1("    F=np.minimum(F,(top+.35*nz(.22,.5)*R-Z)*.8)\n","    torn=nz(.075,.75); F=np.minimum(F,(top+(.26*nz(.22,.5)+.30*torn)*R-Z)*.8)\n")
r1("    for z,a,k,l in knots: a=np.radians(a); p=near(z); A=np.r_[p+c(a)*R*.55,z]; B=np.r_[p+c(a)*(R*.80+l*.62),z+l*.80]; F=bone(F,[A,B],[k*1.15,k],.22); F=bone(F,[A+(B-A)*.62,A+(B-A)*1.5],[k*.42,k*.80],-.0)\n",
"    holes=[]\n    for z,a,k,l in knots: a=np.radians(a); p=near(z); A=np.r_[p+c(a)*R*.50,z]; B=np.r_[p+c(a)*(R*.85+l*.75),z+l*.55]; F=bone(F,[A,A+(B-A)*.7,B],[k*1.10,k*.92,k*1.12],.20); u=(B-A)/np.linalg.norm(B-A); F=np.minimum(F,np.linalg.norm(B-A)-.05+.10*torn-((X-A[0])*u[0]+(Y-A[1])*u[1]+(Z-A[2])*u[2])); holes.append(([A+(B-A)*.45,B+u*.3],[k*.30,k*.78]))\n")
r1("P_=np.array(P_); F=bone(F,P_,k*np.interp(np.arange(m_+1),[0,1,m_-1,m_],[1.5,1.12,.80,.52]),.25); s=np.r_[c(a+1.2),0]; F=bone(F,P_[2:]+s*k*.62+[0,0,.1],k*np.array([.05,.34,.40,.46,.50])[-len(P_[2:]):],0.); tips.append((P_,k,b))",
"P_=np.array(P_); u=unit_(P_[-1]-P_[-2]); o=P_[-1]-u*.45; keep=bone(np.full(F.shape,-9.,np.float32),np.r_[P_,[P_[-1]+u*.5]],k*np.interp(np.arange(m_+2),[0,1,m_-1,m_+1],[1.5,1.08,.86,tip]),.01); F=join(F,np.minimum(keep,.34*torn-((X-o[0])*u[0]+(Y-o[1])*u[1]+(Z-o[2])*u[2])),.22); s=np.r_[c(a+1.2),0]; holes.append((P_[3:]+s*k*.55+[0,0,.1],k*np.array([.04,.30,.44,.58]))); tips.append((P_,k,b))")
r1("F=F+nz(.10,.62)*.050+nz(.26,.34)*.062+nz(.075,.16)*.020; V,Q=nets(F,lo,cell)","F=F+(.06-np.abs(nz(.10,.80))*.085)+nz(.26,.34)*.070+torn*.022\n    for P_,k in holes: F=bone(F,P_,k,0.)\n    V,Q=nets(F,lo,cell)")
r1("def hulk(m,R,top,snags,knots,hollows,seed=0,cell=.085,mat='bogwood',dead='oldbark'):","def hulk(m,R,top,snags,knots,hollows,seed=0,cell=.085,mat='bogwood',dead='oldbark',tip=.62):")
r1("    r=np.random.default_rng(seed); up=max([top+.5]","    unit_=lambda v:v/np.linalg.norm(v); r=np.random.default_rng(seed); up=max([top+.7]")
r1("[z+l*np.cos(q)+.3 for z,a,q,l,k,b in snags]","[z+l*np.cos(q)+.6 for z,a,q,l,k,b in snags]")
# limbs thin out quickly
r1("r1=rad*(.80 if two else .45)","r1=rad*(.72 if two else .40)")
r1("l*r.uniform(.70,.86),r1*.94,lv+1","l*r.uniform(.72,.88),r1*.90,lv+1"); r1("r1*k,lv+1","r1*k*.94,lv+1")
r1("if lv in(1,2,3) and r.random()<.75: q=P_[n//2]; x=unit(np.cross(d,r.normal(size=3))); grow(m,c,r,q,d*.55+x*.85+[0,0,.25],l*.60,rad*.42,min(lv+2,last),last,mid,leaf)","if lv in(1,2,3): q=P_[n//2]; x=unit(np.cross(d,r.normal(size=3))); grow(m,c,r,q,d*.6+x*.8+[0,0,.25],l*.62,rad*.40,min(lv+2,last),last,mid,leaf)")
r1("(8,7,5,4,3,3,3)[lv]","(7,6,4,3,3,3,3)[lv]"); r1("n=(5,4,3,3,2,2,2)[lv]","n=(5,4,3,2,2,1,1)[lv]"); r1("u=r.uniform(.2,1.)*n; j=min(int(u),n-1)","u=r.uniform(.15,1.)*n; j=min(int(u),n-1)")
r1("cell=.080 if hi else .16","cell=.092 if hi else .19"); r1("        for hi in(1,0):\n            m,c=M(),M(); r=np","        for hi in(1,0)[:2 if v<2 else 1]:\n            m,c=M(),M(); r=np")
i=s.index("    for v in range(3):   # what is left of trees that have gone"); j=s.index("    for i,(x,y,k,a) in enumerate(trees)",i)
s=s[:i]+"""    for v in range(3):   # what is left of trees that have gone: a leaning slab that ends in splinters
        m=M(); hulk(m,(.34,.40,.30)[v],.15,[(.25,0,(.48,.20,.75)[v],(1.9,2.3,1.3)[v],(.36,.40,.30)[v],0)],[],[],seed=seed+60+v,cell=.10,tip=.20); S.lib[f'spike{v}']=('m',m)
"""+s[j:]
r1("""f'{q}{i%4}{"n" if np.hypot(x,y)<near else "f"}'""","""f'{q}{i%4}n' if np.hypot(x,y)<near else f'{q}{i%2}f'""")
open('sights.py','w').write(s)
def ed(p,R):
    s=open(p).read()
    for a,b in R: assert s.count(a)==1,(p,s.count(a),a[:80]); s=s.replace(a,b)
    open(p,'w').write(s)
D='../../src/pages/place/tour3d/diorama/'
ed(D+'palette.ts',[("sprig: [112, 138, 52]","sprig: [98, 126, 50]")])
ed(D+'surface.glsl.ts',[("if(kq!=10&&kq!=36) reflectedLight.indirectSpecular+=","if(kq==36&&vB.y>1.5) reflectedLight.directSpecular=vec3(0.); if(kq!=10&&kq!=36) reflectedLight.indirectSpecular+=")])
