# ---------------------------------------------------------------- the pavilion over the water
TAN=np.tan(np.pi/8); octa=lambda f:[(x*f/2,y*f/2) for x,y in((-TAN,-1),(TAN,-1),(1,-TAN),(1,TAN),(TAN,1),(-TAN,1),(-1,TAN),(-1,-TAN))]
APEX,EAVE=7.3,6.05
def _tiles(t,w):
    """height of the tiled roof: t from the top to the eave, w across one face from hip to hip"""
    return APEX-np.interp(t,[0,.055,.234,.474,.713,.88,1.],[0,.02,.60,1.33,1.93,2.30,2.50])-.42*t**2.5*(1-np.minimum(w*w,1.))
def _eave(u): w=np.clip(u/(EAVE*TAN),-1,1); return EAVE-.06+.16*w*w
def _bracket(m,lite):
    """bracket set on a post: four tiers of arms that reach outwards, each with a curled tongue, and bearing blocks between them"""
    X=frame((0,0,0),(1,0,0),(0,1,0),(0,0,1)); box(m,(0,0,.06),(.34,.34,.12),0,I['jadepaint'],rnd=.3); box(m,(0,0,.17),(.44,.44,.12),0,I['tealpaint'],rnd=.5)
    for k in range(4):
        z=.23+.30*k; r=.24+.27*k; P=[(-.34,.20),(-.34,0),(r-.06,0),(r+.06,.03),(r+.20,.12),(r+.33,.27),(r+.20,.235),(r+.05,.20)]   # along the reach, which is -Y
        Y=frame((0,0,z),(0,-1.,0),(1.,0,0),(0,0,1)); extrude(m,P,.12,I['tealpaint'],I['jadepaint'],T=Y,rnd=.5)
        if lite and k%2==0: continue
        for j in range(k+1):
            l=.92+.20*(k-j)+.12*j; h=.17; A=[(-l/2,h),(-l/2,.085),(-l/2+.05,.03),(-l/2+.15,0),(l/2-.15,0),(l/2-.05,.03),(l/2,.085),(l/2,h)]; W=frame((0,-.27*j,z),(1,0,0),(0,1,0),(0,0,1)); extrude(m,A,.10,I['tealpaint'],I['jadepaint'],T=W,rnd=.5)
            if lite: continue
            box(m,(0,-.27*j-.052,z+.10),(l-.24,.006,.045),0,I['tilev'],rnd=.7)
            for x in(-l/2+.09,0,l/2-.09): box(m,(x,-.27*j,z+.235),(.17,.17,.11),0,I['jadepaint'],rnd=.6)
def _celadon(lite,leg=2.75):
    S=H.Scene(); g=S.g('deck'); O,C_=octa(7.8),octa(5.8); edge=lambda R_,i:side(np.array(R_[i]),np.array(R_[(i+1)%8])); wine='winepaint'
    # legs of white stone with beams on them, the floor and the broad rim
    deck(g,octa(7.8),-.10,0.,'plank')
    for i in range(8):
        c=np.array(C_[i]); a=np.arctan2(c[1],c[0]); F=T((*c,0),rz=a)
        for r0,r1,z0,z1 in((.43,.43,-.52-leg-.4,-.52-leg+.72),(.34,.31,-.52-leg+.72,-.50)): V=np.array([(x*r,y*r,z) for r,z in((r0,z0),(r1,z1)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]); g.add(V@F[:3,:3].T+F[:3,3],[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7]],None,I['palegranite'],.6)
        W,L=edge(C_,i); box(g,(L/2,0,-.40),(L,.30,.34),0,I[wine],rnd=.35,T=W); b=np.array(octa(7.5)[i]); d=b-c; l=np.linalg.norm(d); box(g,(0,0,-.40),(l,.24,.30),0,I[wine],rnd=.35,T=T((*((b+c)/2),0),rz=np.arctan2(d[1],d[0])))
        if not lite: extrude(g,[(0,0),(.55,0),(.50,-.10),(.34,-.16),(.28,-.30),(.12,-.36),(.06,-.52),(0,-.56)],.10,I[wine],T=frame((*(c+c/np.linalg.norm(c)*.31),-.55),(*(c/np.linalg.norm(c)),0),(-c[1]/np.linalg.norm(c),c[0]/np.linalg.norm(c),0),(0,0,1)),rnd=.4)
    for i in range(8):
        W,L=edge(O,i); quad(g,W,(0,0,-.52),(0,1.2,-.52),(L,1.2,-.52),(L,0,-.52),wine); bump(g,W,0,L,-.52,.02,.03,wine)
        if not lite: [box(g,(x,-.045,-.25),(.24,.02,.42),0,I['seamgrey'],rnd=.5,T=W) for x in(.12,L-.12)]
        if i==GAP: continue
        # railing: a strip of pale painted panels, fretwork, and a round rail held on lotus heads
        n=3; X=np.linspace(.06,L-.06,n+1); bump(g,W,0,L,.02,.07,.0,wine,.10); bump(g,W,0,L,.29,.345,.0,wine,.09); bump(g,W,0,L,.575,.63,.0,wine,.09); tube(g,[(W@np.array([x,.05,1.02,1]))[:3] for x in(0,L)],.042,wine,8 if not lite else 5)
        quad(g,W,(0,.05,.07),(L,.05,.07),(L,.05,.29),(0,.05,.29),wine)
        for x in X: box(g,(x,.05,.34),(.09,.09,.66),0,I[wine],rnd=.4,T=W); box(g,(x,.05,.80),(.045,.045,.36),0,I['jadepaint'],rnd=.5,T=W)
        for a,b in zip(X[:-1],X[1:]):
            m_=(a+b)/2; w=(b-a-.09)/2
            for s in(-1,1): c=m_+s*w/2; quad(g,W,(c-w*.43,.038,.105),(c+w*.43,.038,.105),(c+w*.43,.038,.255),(c-w*.43,.038,.255),'mintpaint',.5)
            if lite: quad(g,W,(a,.05,.44),(b,.05,.44),(b,.05,.49),(a,.05,.49),wine); continue
            for s in(-1,1): c=m_+s*w/2; box(g,(c,.034,.18),(w*.5,.006,.05),0,I['tealpaint'],rnd=.6,T=W)
            for v in(.405,.515): box(g,(m_,.05,v),(b-a-.2,.03,.028),0,I[wine],rnd=.3,T=W)
            U=np.linspace(a+.10,b-.10,7); [box(g,(u,.05,[.375,.545,.46][j%3]),(.028,.03,[.07,.07,.13][j%3]),0,I[wine],rnd=.3,T=W) for j,u in enumerate(U)]; [box(g,((u+v)/2,.05,.46),(v-u,.03,.028),0,I[wine],rnd=.3,T=W) for u,v in zip(U[2::3],U[3::3])]
        if not lite:
            for x in X[:-1]: c=(W@np.array([x,.05,0,1]))[:3]; lathe(g,[(.03,.84),(.085,.90),(.10,.955),(.05,.985)],10,I['tealpaint'],c=c,cap=False)
    # stair down to the island on the far side
    W,L=edge(O,GAP); n=10; rise=1.83/n
    for i in range(n): box(g,(L/2,-.16-.28*i,-rise*(i+1)),(L-1.1,.32,.05),0,I['plank'],rnd=.5,T=W)
    for s in(.45,L-.45):
        a,b=(W@np.array([s,0,-.1,1]))[:3],(W@np.array([s,-.28*n,-rise*n-.1,1]))[:3]; h=np.array([0,0,1.]); g.add(np.array([a-h*.25,b-h*.25,b+h*.12,a+h*.12]),[[0,1,2,3],[3,2,1,0]],None,I[wine],.5); tube(g,[a+h*.98,b+h*.98],.045,wine,6); lite or [tube(g,[a+(b-a)*t,a+(b-a)*t+h*.98],.035,wine,5,cap=False) for t in(0,.33,.66,1.)]
    # posts with a painted band, the beams between them and the brackets
    f=S.g('frame'); z=3.0
    for i in range(8):
        c=(*C_[i],0); k=8 if lite else 16; turn(f,[(.255,0),(.245,z-.42)],k,wine,c,.35)
        for z0,z1,mat in((z-.42,z-.38,'tilev'),(z-.38,z-.27,'rosepaint'),(z-.27,z-.24,'edgewhite'),(z-.24,z-.10,'mintpaint'),(z-.10,z,'jadepaint')): turn(f,[(.248,z0),(.248,z1)],k,mat,c)
        lathe(f,[(.34,0),(.34,.05),(.27,.10)],14,I['palegranite'],c=c,cap=False)
        W,L=edge(C_,i); box(f,(L/2,0,z-.19),(L,.20,.34),0,I['tealpaint'],rnd=.45,T=W); box(f,(L/2,0,z+.06),(L+.24,.42,.12),0,I['jadepaint'],rnd=.5,T=W)
        if not lite:
            for s in(-1,1):
                for o,w,mat in((.43,.05,'edgewhite'),(.50,.07,'skypaint'),(.57,.05,'goldpaint'),(.66,.10,'jadepaint')):
                    for y in(-.103,.103): box(f,(L/2+s*(L/2-o),y,z-.19),(w,.006,.30),0,I[mat],rnd=.5,T=W)
            box(f,(L/2,0,z-.19),(L-1.5,.212,.06),0,I['tilev'],rnd=.6,T=W)
            extrude(f,[(-.62,0),(-.50,.14),(-.34,.20),(-.20,.38),(0,.50),(.20,.38),(.34,.20),(.50,.14),(.62,0)],.08,I['tealpaint'],I['mintpaint'],T=W@frame((L/2,0,z+.12),(1,0,0),(0,1,0),(0,0,1)),rnd=.6)
    b=M(); _bracket(b,lite); S.lib['celadonarms']=('m',b); S.put('celadonarms',[T((*C_[i],z+.12),rz=np.arctan2(C_[i][1],C_[i][0])+np.pi/2) for i in range(8)]); top=z+.12+1.43
    for i in range(8):
        W,L=edge(octa(5.8),i); box(f,(L/2,0,z+.12+.72),(L,.07,1.30),0,I['jadepaint'],rnd=.25,T=W)   # boards behind the brackets
        for d in(.27,.54,.81): W2,L2=edge(octa(5.8+2*d),i); tube(f,[(W2@np.array([x,0,z+.12+.30*(d/.27)+.62 if d<.8 else top+.05,1]))[:3] for x in(0,L2)],.07 if d<.8 else .12,'tealpaint',5 if lite else 8)
    # eaves: a board ceiling, round rafters and square ones over them
    r=S.g('eaves'); soff=lambda s,w:_tiles(1.,w)-.24+(EAVE-s)*.24-.20*(1-np.minimum(w*w,1.))*0
    for i in range(8):
        p,q=np.array(octa(2.)[i]),np.array(octa(2.)[(i+1)%8]); m_=(p+q)/2; n_=m_/np.linalg.norm(m_); t_=(q-p)/np.linalg.norm(q-p); at=lambda s,u,zz:np.r_[n_*s+t_*u,zz]
        U=np.linspace(-1,1,5 if lite else 11); SS=(3.3,4.6,5.95); grid(r,np.array([[at(s,w*s*TAN,soff(s,w)+.10) for s in SS] for w in U]),I['jadepaint'],smooth=False,rnd=.3,flip=False)
        fr=lambda o,z0,z1,mat:[r.add(np.array([at(_eave(a*EAVE*TAN)+o,a*(EAVE+o)*TAN,_tiles(1.,a)+z0),at(_eave(b_*EAVE*TAN)+o,b_*(EAVE+o)*TAN,_tiles(1.,b_)+z0),at(_eave(b_*EAVE*TAN)+o,b_*(EAVE+o)*TAN,_tiles(1.,b_)+z1),at(_eave(a*EAVE*TAN)+o,a*(EAVE+o)*TAN,_tiles(1.,a)+z1)]),[[0,1,2,3]],None,I[mat],.4) for a,b_ in zip(U[:-1],U[1:])]
        fr(-.08,-.20,-.02,'jadepaint')
        if not lite:
            for u in np.linspace(-2.3,2.3,16):
                s0=max(3.45,abs(u)/TAN+.05); w=u/(EAVE*TAN)
                if s0<5.3: a,b_=at(s0,u,soff(s0,w)),at(5.42,u,soff(5.42,w)-.02); tube(r,[a,b_],.062,'tealpaint',6); r.add(np.array([b_+np.r_[n_*.004,0]+np.r_[t_,0]*.05*np.cos(v)+np.array([0,0,.05*np.sin(v)]) for v in np.arange(6)*np.pi/3]),[[0,1,2,3,4,5]],None,I['mintpaint'],.5)
                s1=max(5.0,abs(u)/TAN+.05)
                if s1<5.8: a,b_=at(s1,u,soff(s1,w)+.06),at(5.93,u,soff(5.93,w)+.05); d=b_-a; l=np.linalg.norm(d); box(r,(l/2,0,0),(l,.085,.085),0,I['jadepaint'],rnd=.6,T=frame(a,d/l,np.r_[t_,0],np.cross(d/l,np.r_[t_,0])))
        h_=np.array(octa(2.)[i]); h_/=np.linalg.norm(h_); R_=lambda s:s/np.cos(np.pi/8)     # hip rafter under the corner
        tube(r,[np.r_[h_*R_(3.2),soff(3.2,1.)-.05],np.r_[h_*R_(5.9),soff(5.9,1.)-.02]],.12,'tealpaint',6)
        # tiles: pans under rows of covers, closed with round ends at the eave
        k=S.g('tiles'); ts=np.linspace(.07,1.,5 if lite else 12); wv=np.linspace(-1,1,5 if lite else 9); P=np.array([[at(t*(_eave(w*EAVE*TAN)),w*t*EAVE*TAN,_tiles(t,w)) for t in ts] for w in wv]); grid(k,P,I['tilecv'],uv=np.stack([np.array([[w*t*EAVE*TAN for t in ts] for w in wv]),np.array([[t*6.6 for t in ts] for w in wv])],-1),smooth=True,rnd=.5,flip=True)
        step=.50 if lite else .288; rows=int(EAVE*TAN/step)
        for u in np.arange(-rows,rows+1)*step:
            s0=max(.42,abs(u)/TAN+.03); e=_eave(u); 
            if s0>e-.3: continue
            ss=np.linspace(s0,e+.03,3 if lite else 9); a_=np.linspace(0,np.pi,3 if lite else 6); rr=.13 if lite else .082; G_=np.array([[at(s,u+rr*np.cos(v),_tiles(min(s/EAVE,1.),u/max(s*TAN,1e-6))+rr*np.sin(v)*1.05-.01) for s in ss] for v in a_]); grid(k,G_,I['tilev'],uv=np.stack([np.array([[v*rr for s in ss] for v in a_]),np.array([[s for s in ss] for v in a_])],-1),smooth=True,rnd=.35+.3*((int(round(u/step))*7+i*3)%5)/4,flip=False)
            if not lite: zc=_tiles(min(e/EAVE,1.),u/(EAVE*TAN)); k.add(np.array([at(e+.035,u+.086*np.cos(v),zc-.005+.086*np.sin(v)) for v in np.arange(10)*np.pi/5]),[list(range(10))],None,I['tilev'],.75)
        if not lite:
            for u in np.arange(-rows-.5,rows+1)*step:
                if abs(u)<2.45: e=_eave(u); zc=_tiles(1.,u/(EAVE*TAN)); k.add(np.array([at(e+.02,u-.06,zc+.01),at(e+.02,u+.06,zc+.01),at(e+.03,u+.04,zc-.09),at(e+.03,u-.04,zc-.09)]),[[3,2,1,0]],None,I['tilev'],.3)
        # hip ridge: two courses and a round cover, a stub with an upright end tile, then the covers alone to the tip
        tt=np.linspace(.07,.90,4 if lite else 12); path=np.array([np.r_[h_*R_(EAVE*t),_tiles(t,1.)+.02] for t in tt]); sweep(k,[(-.16,0),(.16,0),(.16,.10),(.12,.12),(.12,.17),(.06,.245),(-.06,.245),(-.12,.17),(-.12,.12),(-.16,.10)],path,I['tilev'],rnd=.55)
        t2=np.linspace(.90,1.03,2 if lite else 5); sweep(k,[(-.13,0),(.13,0),(.13,.06),(.05,.13),(-.05,.13),(-.13,.06)],np.array([np.r_[h_*R_(EAVE*t),_tiles(min(t,1.),1.)+.02+max(0,t-.95)*1.4] for t in t2]),I['tilev'],rnd=.5)
        E=frame((*(h_*R_(EAVE*.905)),_tiles(.905,1.)),(-h_[1],h_[0],0),(-h_[0],-h_[1],0),(0,0,1)); extrude(k,[(-.19,.0),(.19,.0),(.21,.22),(.13,.42),(0,.50),(-.13,.42),(-.21,.22)],.07,I['tilev'],T=E,rnd=.7)
    # collar of pierced tiles and the gilt lotus bud
    k=S.g('tiles'); q_=12 if lite else 28; turn(k,[(.66,APEX-.16),(.66,APEX-.06),(.60,APEX-.04),(.60,APEX+.34),(.66,APEX+.36),(.66,APEX+.44),(.30,APEX+.46)],q_,'tilev')
    if not lite: [box(k,(.60,0,APEX+h),(.05,.10,.10),0,I['dark'],rnd=.5,T=T(rz=a+o)) for h,o in((.04,0),(.17,.131),(.29,0)) for a in np.arange(24)*np.pi/12]; [box(k,(.615,0,APEX+h),(.05,.158,.028),0,I['tilev'],rnd=.7,T=T(rz=a)) for h in(-.02,.105,.23) for a in np.arange(24)*np.pi/12]
    turn(S.g('gilt'),[(r_,APEX+.44+h) for r_,h in((.46,0),(.46,.18),(.42,.23),(.30,.27),(.29,.33),(.35,.38),(.35,.45),(.27,.51),(.20,.58),(.24,.64),(.35,.76),(.38,.86),(.33,.89),(.35,.98),(.36,1.10),(.32,1.26),(.23,1.40),(.11,1.51),(.01,1.56))],12 if lite else 30,'goldleaf')
    return S
def celadon(): return _celadon(True),_celadon(False),[pt('celadonroof',0,-4.,5.9),pt('stonelegs',-1.2,-3.3,-1.6)]
