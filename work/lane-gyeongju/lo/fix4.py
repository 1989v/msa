p='lotteworld.py'; t=open(p).read()
def r(a,b,n=1):
    global t
    assert t.count(a)>=1,a[:90]; t=t.replace(a,b) if n==0 else t.replace(a,b,n)
r("'cornicewhite'","'cleanwhite'",0)
# ---- store: windows only on the front that has them, plant and garden on the roof
a=t.index("    P=mass(STORE,72.6)\n"); b=t.index("    mass([(-163.9,54.)",a)
t=t[:a]+"""    P=mass(STORE,72.6,roof='stonepanel',rim=3.6)
    W,l=face((91.8,67.7),(128.5,48.5)); k=(l-4.)/10
    for z0,z1 in((64.6,66.6),(67.2,69.4)): quad(g,W,(2.2,-.08,z0),(l-2.,-.08,z0),(l-2.,-.08,z1),(2.2,-.08,z1),'parkdark')
    for z in(47.,51.5,56.,60.5): [quad(g,W,(2.+k*i+.8,-.08,z),(2.+k*i+3.1,-.08,z),(2.+k*i+3.1,-.08,z+2.),(2.+k*i+.8,-.08,z+2.),'parkdark') for i in range(10)]
    W,l=face((128.5,48.5),(182.1,65.3)); bump(g,W,14.,33.,41.,50.5,3.2,WHITE); quad(g,W,(17.5,-3.26,44.5),(29.,-3.26,44.5),(29.,-3.26,49.),(17.5,-3.26,49.),'parkdark')
    bed=lambda Q,z0,z1,side,top:(flat(g,Q,z1,top),[quad(g,face(Q[i],Q[(i+1)%len(Q)])[0],(0,0,z0),(face(Q[i],Q[(i+1)%len(Q)])[1],0,z0),(face(Q[i],Q[(i+1)%len(Q)])[1],0,z1),(0,0,z1),side) for i in range(len(Q))])
    R_=lambda *q:ccw(np.array(q,float))
    bed(R_((118.5,66.7),(103.9,106.4),(113.1,109.8),(128.1,70.1)),69.,75.,'cleanwhite','cleanwhite'); bed(R_((135.,72.9),(132.3,80.3),(162.3,90.4),(164.8,83.)),69.,75.,'cleanwhite','cleanwhite')
    fan=M(); turn(fan,(0,0),[(1.9,0),(2.05,.25),(1.95,1.5)],'cleanwhite',8 if lite else 14); disc(fan,(0,0),1.9,.9,'slatepanel',8 if lite else 14); [box(fan,(0,0,1.05),(3.5,.34,.08),0,I['silverpanel'],.5,T=T(rz=a_)) for a_ in(0.,np.pi/3,2*np.pi/3)] if not lite else None
    nm='lw_fan'+('_far' if lite else ''); S.lib[nm]=('m',fan); S.put(nm,[T((*(np.array((119.4,70.4))+np.array((-11.4,35.1))*i/7),75.)) for i in range(8)]+[T((*(np.array((135.8,77.4))+np.array((24.7,8.2))*i/5),75.)) for i in range(6)]+[T((*q,70.6),s=(.8,)*3) for q in((132.8,117.8),(141.2,113.1),(126.,121.),(148.,110.))])
    for i in range(0 if lite else 9): c=np.array((127.,70.9))+np.array((-14.5,38.2))*(i+.5)/9; box(g,(.0,0,72.),(.12,3.6,4.6),0,I['slatepanel'],.5,T=T((*c,0),rz=.36))
    bed(R_((87.8,87.),(102.6,91.6),(97.1,111.3),(81.4,105.5)),69.,75.2,WHITE,GREEN); bed(R_((126.,61.),(137.5,64.8),(136.2,68.4),(124.8,64.6)),69.,72.6,'cleanwhite','slatepanel'); bed(R_((161.,68.5),(166.5,70.2),(164.2,75.8),(159.,74.)),69.,72.4,'cleanwhite','terraceblue')
    bed(R_((133.5,83.),(150.8,88.3),(141.9,107.),(131.,115.),(112.,113.6),(118.5,96.)),69.,69.9,'stonepanel','lawn'); flat(g,R_((136.4,90.4),(143.,93.),(139.,100.5),(128.4,101.4)),70.,GREEN)
    for a,b in(((79.4,105.1),(91.8,68.8)),((91.8,68.8),(128.6,49.6)),((128.6,49.6),(181.5,66.2))):       # lattice gangway round the edge
        W,l=face(a,b); quad(g,W,(0,.3,72.9),(l,.3,72.9),(l,4.2,72.9),(0,4.2,72.9),'alupanel'); at=lambda x,y,z:W[:3,:3]@np.array([x,y,z])+W[:3,3]
        for y,z in((.3,73.9),(4.2,73.9),(4.2,71.)): tube(g,np.array([at(0,y,z),at(l,y,z)]),.09,'cleanwhite',4,cap=False)
        if not lite: n_=max(2,round(l/4.)); [tube(g,np.array([at(l*i/n_,4.2,69.2),at(l*i/n_,4.2,73.9)]),.08,'cleanwhite',4,cap=False) for i in range(n_+1)]; [tube(g,np.array([at(l*i/n_,4.2,71. if i%2 else 73.),at(l*(i+1)/n_,4.2,73. if i%2 else 71.)]),.06,'cleanwhite',4,cap=False) for i in range(n_)]
    f=np.linspace(0,2*np.pi,13 if lite else 29)       # steel hoops over the corner of the crossing
    for c,a_ in(((172.,98.),.5),((168.,103.),.8),((163.,108.),1.1),((157.,112.5),1.4)): tube(g,np.c_[c[0]+np.cos(a_)*np.cos(f)*7.,c[1]+np.sin(a_)*np.cos(f)*7.,76.+np.sin(f)*7.],.16,'silverpanel',4,cap=False)
"""+t[b:]
# ---- lower blocks north of the hall
r("    for x,y,a,b,h in((-50,52,30,16,5.),(-8,62,22,20,7.),(32,78,26,10,3.),(50,98,22,12,6.)): box(g,(x,y,36+h/2),(a,b,h),0,I['paleslab'],.5,T=T((0,0,0)))\n","""    u=np.array((.955,.298)); v=np.array((-.298,.955)); o=np.array((-83.3,23.8))
    for x,y,a,b,h,m,top in((12,26,20,42,5.,WHITE,'paleslab'),(46,12,34,14,1.2,'cleanwhite',GREEN),(44,34,30,18,4.,WHITE,GREEN),(86,24,12,44,6.,'slatepanel','slatepanel'),(112,14,26,18,1.,'cleanwhite',GREEN),(112,37,30,14,4.5,WHITE,'paleslab'),(143,22,20,34,5.,WHITE,'paleslab')):
        c=o+u*x+v*y; M_=T((*c,35.4),rz=np.arctan2(u[1],u[0])); box(g,(0,0,h/2),(a,b,h),0,I[m],.5,T=M_); q=[(-a/2+.3,-b/2+.3),(a/2-.3,-b/2+.3),(a/2-.3,b/2-.3),(-a/2+.3,b/2-.3)]; flat(g,[(M_[:2,:2]@np.array(p_)+M_[:2,3]) for p_ in q],35.4+h+.03,top)
        if not lite and top=='paleslab': [box(g,(x_,y_,h+.8),(3.,2.,1.6),0,I['cleanwhite'],.5,T=M_) for x_ in(-a/4,a/4) for y_ in(-b/4,0,b/4)]
    # parking deck on the roof of the west block
    K=[(-263.4,16.3),(-252.9,30.2),(-218.7,40.1),(-205.,28.3),(-169.4,-92.),(-174.1,-102.4),(-212.6,-113.1),(-233.6,-102.5),(-267.3,3.3)]; K=mass(K,24.6,roof='cityasphalt',rim=1.2)
    for i in range(len(K)):
        W,l=face(K[i],K[(i+1)%len(K)])
        if l>30: [quad(g,W,(2.,-.06,z),(l-2.,-.06,z),(l-2.,-.06,z+1.9),(2.,-.06,z+1.9),'parkdark') for z in(4.,8.,12.,16.,20.)]
    d_=np.array((-169.4+205.,-92.-28.3)); d_/=np.hypot(*d_); w_=np.array((-d_[1],d_[0])); ob=lambda a,b:np.array((-205.,28.3))+d_*a-w_*b
    for i in range(0 if lite else 30):
        for y0 in(14.,27.,45.): p0,p1=ob(14+i*3.3,y0),ob(14+i*3.3+3.4,y0+(6. if y0!=27. else 6.)); n_=(p1-p0)/np.hypot(*(p1-p0)); n_=np.array((-n_[1],n_[0]))*.11; g.add(np.array([(*(p0-n_),23.46),(*(p0+n_),23.46),(*(p1+n_),23.46),(*(p1-n_),23.46)]),[[0,1,2,3],[3,2,1,0]],None,I['cleanwhite'],.5)
""")
r("37.,roof='skycloth',seam=False)","37.,roof='terraceblue',seam=False)")
r("uv=np.array([[(u,f*r/1.6) for f in fi] for u in(0,19.)])","uv=np.array([[(u,f*r/1.05) for f in fi] for u in(0,30.)])"); r("uv=np.array([[(t*r/1.6,k*5) for k in w] for t in A])","uv=np.array([[(t/np.pi*18,k*6) for k in w] for t in A])")
r("    Q=[(-102.6,-62.5),(-84.8","""    C=np.array([(-149.6,-69.5),(-157.5,-63.5),(-163.6,-56.),(-167.,-47.),(-167.6,-37.5),(-165.6,-28.)]); N_=np.gradient(C,axis=0); N_/=np.hypot(*N_.T)[:,None]; N_=np.c_[N_[:,1],-N_[:,0]]       # curved canopy on the far edge of the terrace
    grid(g,np.stack([np.c_[C+N_*3.4,np.full(6,40.6)],np.c_[C-N_*.8,np.full(6,40.2)]],1),I['paleaqua'],smooth=True,rnd=.5); grid(g,np.stack([np.c_[C+N_*3.4,np.full(6,40.2)],np.c_[C-N_*.8,np.full(6,39.8)]],1),I['paleaqua'],smooth=True,rnd=.5,flip=True)
    for e,z in((3.4,40.6),(-.8,40.2)): grid(g,np.stack([np.c_[C+N_*e,np.full(6,z)],np.c_[C+N_*e,np.full(6,z-.9)]],1),I['paleaqua'],smooth=True,rnd=.5); grid(g,np.stack([np.c_[C+N_*e,np.full(6,z)],np.c_[C+N_*e,np.full(6,z-.9)]],1),I['paleaqua'],smooth=True,rnd=.5,flip=True)
    Q=[(-102.6,-62.5),(-84.8""")
r("R=mass(Q,46.,roof='aquaglass',seam=False)","R=mass(Q,46.,roof='netteal',seam=False)")
r("glaze(g,W,0,l,46.,53.,'tealglass',3.,3.5)","quad(g,W,(0,0,46.),(l,0,46.),(l,0,53.),(0,0,53.),'netteal'); quad(g,W@np.diag([-1,-1,1,1.]),(-l,-.3,46.),(0,-.3,46.),(0,-.3,53.),(-l,-.3,53.),'netteal')")
r("quad(g,W@np.diag([-1,-1,1,1.]),(-l,-.5,46.),(0,-.5,46.),(0,-.5,54.4),(-l,-.5,54.4),WHITE); ","")
r("quad(g,W,(0,0,42.),(l,0,42.),(l,0,54.4),(0,0,54.4),WHITE); ","")
r("joints(g,W,l,42.6,54.) if not lite else None; bump(g,W,0,l,54.4,54.6,.0,WHITE,y=.25)","joints(g,W,l,42.2,46.) if not lite else None; at=lambda x,y,z:W[:3,:3]@np.array([x,y,z])+W[:3,3]; [tube(g,np.array([at(0,y,z),at(l,y,z)]),.14,'cleanwhite',4,cap=False) for y,z in((.4,46.4),(4.,46.6),(.4,48.6))]; [tube(g,np.array([at(x,.4,46.),at(x,2.2,50.6)]),.12,'cleanwhite',4,cap=False) for x in np.linspace(.5,l-.5,6 if lite else 14)]")
r("for x in np.linspace(.4,l-.4,max(2,round(l/(9 if lite else 4.5)))): bump(g,W,x-.14,x+.14,46.,54.,.28,'cleanwhite')","[bump(g,W,x-.14,x+.14,46.,54.,.28,'cleanwhite') for x in np.linspace(.4,l-.4,max(2,round(l/(9 if lite else 4.5))))] if not front else None")
r("bump(g,W,0,l,53.,54.,.3,'cleanwhite') if not front else None","(bump(g,W,-.4,l+.4,53.,54.6,.9,'cleanwhite'),bump(g,W,-.4,l+.4,53.,54.6,.0,'cleanwhite',y=1.1)) if not front else None")
# ---- the white block at the crossing: shed under a blue roof, steel arbour
a=t.index("    box(g,(0,0,35.2),(13.,16.,5.4)"); b=t.index("    return S\n",a)
t=t[:a]+"""    W=T((223.5,-8.5,32.),rz=1.26); box(g,(0,0,2.9),(19.,13.,5.8),0,I[WHITE],.5,T=W); g.add(np.array([(-9.9,-6.9,5.9),(9.9,-6.9,5.9),(9.9,0,7.4),(-9.9,0,7.4),(9.9,6.9,5.9),(-9.9,6.9,5.9)])@W[:3,:3].T+W[:3,3],[[0,1,2,3],[3,2,4,5]],None,I['terraceblue'],.5); [g.add(np.array([(e*9.5,-6.5,5.8),(e*9.5,6.5,5.8),(e*9.5,0,7.3)])@W[:3,:3].T+W[:3,3],[[0,1,2],[2,1,0]],None,I[WHITE],.5) for e in(-1,1)]
    W=T((212.,19.,32.),rz=1.26); k=5 if lite else 11       # arbour of bent steel tubes over the terrace behind it
    for x in np.linspace(-16,16,k): y=np.linspace(-11,11,7 if lite else 13); tube(g,np.c_[np.full(len(y),x),y,7.6+1.5*(1-(y/11)**2)]@W[:3,:3].T+W[:3,3],.16,'cleanwhite',4,cap=False); [tube(g,np.array([(x,e*11,0),(x,e*11,7.6)])@W[:3,:3].T+W[:3,3],.14,'cleanwhite',4,cap=False) for e in(-1,1)]
    for y in np.linspace(-11,11,3 if lite else 7): tube(g,np.array([(-16,y,7.7+1.5*(1-(y/11)**2)),(16,y,7.7+1.5*(1-(y/11)**2))])@W[:3,:3].T+W[:3,3],.10,'cleanwhite',4,cap=False)
    c=np.array((190.,32.)); E_=np.linspace(0,2*np.pi,25); q=np.c_[c[0]+np.cos(1.9)*np.cos(E_)*19-np.sin(1.9)*np.sin(E_)*6.5,c[1]+np.sin(1.9)*np.cos(E_)*19+np.cos(1.9)*np.sin(E_)*6.5]; flat(g,q[:-1],32.9,PANE); tube(g,np.c_[q,np.full(25,33.)],.25,'cleanwhite',4,cap=False)
"""+t[b:]
open(p,'w').write(t)
