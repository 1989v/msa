# 광장시장 마지막 차례의 고침을 gwangjang.py 에 넣는다
import os
p='gwangjang.py'; s=open(os.environ['S']+'/gwangjang.gm9.py').read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
GOODS='''# ---------------------------------------------------------------- goods, lamps and dishes
def turned(m,prof,n,mats,c=(0,0,0),sx=1.,sy=1.,rnd=.5,T_=None):
    """round thing with a smooth side. prof: (reach, height) from the foot to the top, a point given twice makes a sharp edge. mats: one paint, or one for each step of the profile"""
    a=np.arange(n)/n*2*np.pi; V=np.concatenate([np.c_[r*sx*np.cos(a),r*sy*np.sin(a),np.full(n,float(z))] for r,z in prof])+A_(c); F=[]; MT=[]
    for i,((r0,z0),(r1,z1)) in enumerate(zip(prof[:-1],prof[1:])):
        if abs(r0-r1)+abs(z0-z1)<1e-6: continue
        for j in range(n): k=(j+1)%n; F.append([i*n,(i+1)*n+k,(i+1)*n+j] if r0<1e-5 else [i*n+j,i*n+k,(i+1)*n] if r1<1e-5 else [i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j]); MT.append(I[mats if isinstance(mats,str) else mats[i]])
    m.add(V if T_ is None else put_(T_,V),F,None,MT,rnd,True)
def along(p,q):
    """axes with z from p to q"""
    p,q=A_(p),A_(q); w=(q-p)/np.linalg.norm(q-p); u=np.cross(UP if abs(w[2])<.9 else A_([1.,0,0]),w); u/=np.linalg.norm(u); return frame(p,u,np.cross(w,u),w)
def stick(m,p,q,r,mat,n=8,rnd=.5): L=float(np.linalg.norm(A_(q)-A_(p))); turned(m,[(0,-.5*r),(.72*r,-.3*r),(r,.12*r),(r,L-.12*r),(.72*r,L+.3*r),(0,L+.5*r)],n,mat,rnd=rnd,T_=along(p,q))
def coil(m,c,R,r,mat,n=16,k=7):
    a,b=np.linspace(0,2*np.pi,n+1),np.linspace(0,2*np.pi,k+1); P=np.stack([np.stack([c[0]+(R+r*np.cos(v))*np.cos(a),c[1]+(R+r*np.cos(v))*np.sin(a),c[2]+r*np.sin(v)+0*a],1) for v in b],1); grid(m,P,I[mat],smooth=True,rnd=.5,flip=False)
def dome(m,c,a,b,h,mat,k,n=14,rings=4,rough=.12):
    """goods heaped up loosely"""
    t=np.linspace(0,2*np.pi,n+1); V=[]
    for i in range(rings): f=i/rings*np.pi/2; e=1+rough*(k.random(n)-.5)*2; e=np.r_[e,e[0]]; V.append(np.c_[c[0]+a*np.cos(f)*e*np.cos(t),c[1]+b*np.cos(f)*e*np.sin(t),c[2]+h*np.sin(f)*(1+(e-1)*.8*(i>0))])
    V.append(np.c_[np.full(n+1,c[0]),np.full(n+1,c[1]),np.full(n+1,c[2]+h)]); grid(m,np.stack(V,1),I[mat],smooth=True,rnd=float(k.random()))
def dish(m,x,y,z,w,d,h,mat,floor=None):
    """open tray with a rim"""
    Q=[(.47*w,.46*d,0),(.5*w,.5*d,h),(.475*w,.472*d,h),(.45*w,.44*d,.3*h)]; V=A_([(x+a*u,y+b*v,z+e) for a,b,e in Q for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]); F=[[i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j] for i in range(3) for j in range(4)]; m.add(V,F,None,I[mat],.5); m.add(V[12:],[[0,1,2,3]],None,I[floor or mat],.5)
def basin(m,x,y,z,r,h,mat,n=20): turned(m,[(.74*r,0),(.93*r,.72*h),(r,h),(1.04*r,1.02*h),(1.02*r,1.08*h),(.95*r,1.02*h),(.86*r,.60*h),(0,.56*h)],n,mat,c=(x,y,z))
def cake(m,x,y,z,r,t,mat,n=16,top=True): turned(m,[(.90*r,0),(r,.45*t),(.92*r,t)]+([(0,1.08*t)] if top else []),n,mat,c=(x,y,z))
def rolled(m,x,y,z,L,r,core,n=12): turned(m,[(0,0),(.40*r,0),(.40*r,0),(.86*r,0),(.86*r,0),(r,.02),(r,.02),(r,L),(r,L),(0,L)],n,[core,core,'ricewhite','ricewhite','laverblack','laverblack','laverblack','laverblack','laverblack'],T_=T((x,y,z),rx=-np.pi/2))
CORE=('sauceglow','packyellow','herbgreen')
def rollpile(m,x,y,z,L,r,rows,k):
    for lv,n in enumerate(rows): [rolled(m,x+(j-(n-1)/2)*2.0*r,y+k.uniform(-.006,.006),z+r+1.74*r*lv,L,r,CORE[(j+lv)%3]) for j in range(n)]
def redpan(m,x,y,z,w,d,k,n=16):
    dish(m,x,y,z,w,d,.065,'satinsteel','packred'); a,b=w*.44,d*.43; quad(m,[(x-a,y-b,z+.046),(x+a,y-b,z+.046),(x+a,y+b,z+.046),(x-a,y+b,z+.046)],'sauceglow',rnd=.3)
    for _ in range(n): u,v,t=x+k.uniform(-.78,.78)*a,y+k.uniform(-.78,.78)*b,k.uniform(0,3.14); e=A_([np.cos(t),np.sin(t),0])*.036; stick(m,A_([u,v,z+.050])-e,A_([u,v,z+.054])+e,.0135,'ricecake' if k.random()<.72 else 'packcream',7)
def tuns(m,x,y,z,w,d,mats,k):
    """tubs of side dishes, two by two"""
    for i,c in enumerate(mats): u,v=x+(i%2-.5)*w/2,y+(i//2-.5)*d/2; dish(m,u,v,z,w*.47,d*.47,.06,'satinsteel' if i%3 else 'packcream'); dome(m,(u,v,z+.035),w*.205,d*.20,.055+.03*k.random(),c,k,12,3,.22)
WARE=('jeon','gimbap','tteok','sundae','banchan','salad','basins','packs')
def ware(v):
    """what lies on .46 by .50 m of a counter; the lane is towards -y"""
    m=M(); k=np.random.default_rng(WARE.index(v)+40)
    if v=='jeon':
        dish(m,0,.11,0,.44,.25,.04,'satinsteel'); [cake(m,x+k.uniform(-.008,.008),.11+k.uniform(-.008,.008),.014+.021*j,.092,.021,'friedgold' if (j+i)%3 else 'ochrepanel',14,j==n-1) for i,(x,n) in enumerate(((-.108,7),(.108,5))) for j in range(n)]
        dish(m,0,-.13,0,.44,.22,.035,'satinsteel')
        for i in range(11): t=k.uniform(-.5,.5); e=A_([np.sin(t),np.cos(t),0])*.05; c=A_([-.16+.032*i,-.13+k.uniform(-.02,.02),.030+.026*(i%2)]); stick(m,c-e,c+e,.019,'friedgold' if i%4 else 'kraftboard',7)
    elif v=='gimbap': dish(m,0,0,0,.45,.46,.025,'satinsteel'); rollpile(m,0,-.20,.010,.38,.033,(6,5,4),k)
    elif v=='tteok': redpan(m,0,0,0,.45,.46,k,20)
    elif v=='sundae':
        dish(m,0,.05,0,.45,.36,.035,'satinsteel'); [coil(m,(x,.06,z),R,.023,'bloodsausage') for x,R,z in((-.11,.088,.034),(-.11,.042,.034),(-.11,.066,.074),(.12,.076,.034),(.12,.032,.034))]
        for i in range(9): turned(m,[(0,0),(.023,0),(.023,0),(.023,.016),(.023,.016),(0,.016)],10,['liverbrown','liverbrown','bloodsausage','bloodsausage','liverbrown'],T_=T((-.17+.042*i,-.17,.030),rx=.9))
        dish(m,0,-.18,0,.45,.10,.022,'packcream')
    elif v=='banchan': tuns(m,0,0,0,.45,.48,('sauceglow','herbgreen','packyellow','bloodsausage'),k)
    elif v=='salad': tuns(m,0,0,0,.45,.48,('ricewhite','sauceglow','friedgold','herbgreen'),k)
    elif v=='basins': [(basin(m,x,y,0,.105,.085,c,16),dome(m,(x,y,.05),.088,.088,.062,g_,k,12,3,.07)) for x,y,c,g_ in((-.11,-.12,'packred','kraftboard'),(.11,-.12,'satinsteel','friedgold'),(-.11,.12,'satinsteel','liverbrown'),(.11,.12,'packred','packcream'))]
    else:
        for y,z in((-.13,0.),(.12,.05)):
            dish(m,0,y,z,.45,.23,.075,'kraftboard')
            for i in range(6): c=('packred','packcream','packblue','packyellow','packgreen','ricewhite')[int(k.integers(6))]; bx(m,(-.175+.070*i,y,z+.085),(.060,.17,.10),c,T(rx=0.)@T((0,0,0),rx=.0),k.random())
    return m
def bag(m,x,w,h,mat,d=.055,top='packcream',k=.5):
    """packet: full below, pinched flat along the top"""
    n=10; a=np.arange(n)/n*2*np.pi+np.pi/n; ux,uy=np.sign(np.cos(a))*np.abs(np.cos(a))**.55,np.sign(np.sin(a))*np.abs(np.sin(a))**.8; L=((.82,.8,0),(.98,1.,.18*h),(1.,.9,.55*h),(.95,.34,.86*h),(1.,.06,h)); V=np.concatenate([np.c_[x+w/2*e*ux,d*f*uy,np.full(n,z)] for e,f,z in L]); m.add(V,[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(len(L)-1) for j in range(n)],None,[I[top if i==2 else mat] for i in range(len(L)-1) for j in range(n)],k,True)
def bottle(m,x,h,r,mat,cap='ricewhite',n=9,y=0.): turned(m,[(.9*r,0),(r,.03*h),(r,.62*h),(.34*r,.84*h),(.34*r,.90*h),(.46*r,.90*h),(.46*r,h),(0,h)],n,[mat,mat,mat,mat,cap,cap,cap],c=(x,y,0))
def tin(m,x,h,r,mat,lid_='zincsteel',n=10): turned(m,[(r,0),(r,.86*h),(1.05*r,.86*h),(1.05*r,h),(1.05*r,h),(0,h)],n,[mat,lid_,lid_,lid_,lid_],c=(x,0,0))
PACK=('packred','packcream','packblue','packyellow','packgreen','ricewhite','kraftboard','liverbrown')
def shelfrow(v):
    """a metre of a shelf: packets, bottles, tins and boxes, a few of a kind side by side"""
    m=M(); k=np.random.default_rng(v+70); x=-.49; c=lambda:PACK[int(k.integers(len(PACK)))]
    while x<.40:
        t=int(k.integers(4)) if v<5 else 1+int(k.random()<.25); n=int(k.integers(2,5)); col,cap=c(),c()
        for i in range(n):
            if t==0: w=.135; x+w<.5 and bag(m,x+w/2,w*.95,.20,col,.055,cap,k.random())
            elif t==1: w=.072; x+w<.5 and bottle(m,x+w/2,.235,.031,('packgreen','liverbrown','packyellow','herbgreen','packred')[(v+n)%5],cap)
            elif t==2: w=.088; x+w<.5 and tin(m,x+w/2,.15,.039,col)
            else: w=.110; x+w<.5 and (bx(m,(x+w/2,0,.10),(w*.94,.11,.20),col),quad(m,[(x+w*.12,-.0565,.07),(x+w*.88,-.0565,.07),(x+w*.88,-.0565,.14),(x+w*.12,-.0565,.14)],'ricewhite' if col!='ricewhite' else 'packred'))
            x+=w
        x+=.012
    return m
def lamp(m,c,n=16,cord=.5):
    """bulb of a market stall: a milky globe on a white neck in a black socket"""
    turned(m,[(0,-.102),(.046,-.094),(.080,-.066),(.096,-.022),(.094,.018),(.082,.040),(.082,.040),(.058,.078),(.038,.125),(.038,.125),(.031,.13),(.029,.19),(.008,.205)],n,['hotbulb']*6+['cleanwhite']*3+['blackmetal']*3,c=c); rod(m,(c[0],c[1],c[2]+.2),(c[0],c[1],c[2]+.2+cord),.007,'blackmetal',3)
def lampkind():
    m=M(); lamp(m,(0,0,0),cord=.42); return m
class Shop:
    """things that stand in a street many times over: each is built once and set down where it is wanted"""
    def __init__(s,S): s.S=S; s.at={}
    def put(s,name,W): s.at.setdefault(name,[]).append(W)
    def done(s):
        for n,v in s.at.items(): s.S.lib[n]=('m',lampkind() if n=='lamp' else shelfrow(int(n[2:])) if n[:2]=='sh' else ware(n[2:])); s.S.put(n,v)
'''
sub("def knoll(g,W,x,y,z,a,b,h,mat,k):",GOODS+"def knoll(g,W,x,y,z,a,b,h,mat,k):")
sub("HEAPS=('postred','ringorange','ochrepanel','honeypanel','maroon','limepaint','discream','rosepaint','brownsteel','tilegreen','boomyellow','cleanwhite'); DRINK=('tilegreen','ringorange','cleanwhite','postred','boomyellow','skypaint','brownsteel')",
    "HEAPS=('friedgold','sauceglow','laverblack','kraftboard','herbgreen','packcream','bloodsausage','packyellow','ricewhite'); DRINK=('packgreen','packyellow','ricewhite','packred','packblue','liverbrown')")
# shops of a street
sub("def stallfront(g,W,L,low,fine,r,cloth=False,unit=3.5):","def stallfront(g,W,L,low,fine,r,cloth=False,unit=3.5,K=None):")
sub("dried goods in crates, price boards over it all. cloth: bolts and folded bedding instead\"\"\"","dried goods in crates, price boards over it all. cloth: bolts and folded bedding instead. K: takes the things that are repeated, see Shop\"\"\"")
sub("c(('satinsteel','satinsteel','signred','honeypine','signyellow'))","c(('satinsteel','satinsteel','satinsteel','signred','kraftboard'))")
sub("            for e in range(m):\n                u=x-h/2+h*(e+.5)/m\n                for v in((-.28,-.58) if fine else (-.42,)):","            menu_=[c(WARE[:6]) for _ in range(3)]\n            for e in range(m):\n                u=x-h/2+h*(e+.5)/m\n                if fine: K.put('w_'+menu_[e*3//m],W@T((u,-.44,.888))); continue\n                for v in(-.42,):")
a="                for z in((.32,.68,1.04,1.38) if fine else (.6,1.2)):\n"; i=s.index(a); j=s.index("            for e in range(5 if fine else 1): bx(g,(x+h*.33"); s=s[:i]+"                for z in((.32,.68,1.04,1.38) if fine else (.6,1.2)):\n                    if fine: bx(g,(u,-.475,z-.01),(bw*.80,.07,.015),'zincsteel',W); K.put(f'sh{int(k.integers(5,8))}',W@T((u,-.505,z),s=(bw*.80,.62,1.))); continue\n                    col=c(DRINK); [bx(g,(u+bw*.76*((f+.5)/2-.5),-.485,z+.13),(bw*.76/2*.72,.03,.4),col,W,k.random()) for f in range(2)]\n"+s[j:]
sub("c(('cleanwhite','honeypanel','ochrepanel','honeypanel')),W,k.random())\n        else:   # crates","c(('ricewhite','kraftboard','kraftboard','packcream')),W,k.random())\n        else:   # crates")
sub("c(('blue','postred','cleanwhite','honeypanel')),W); knoll(g,W,u,y,z+.09,","c(('packblue','packred','ricewhite','kraftboard')),W) if not fine else K.put('w_'+c(('basins','packs','packs','salad')),W@T((u,y,z+.004),s=(h/m/.47,.76,1.))); fine or knoll(g,W,u,y,z+.09,")
i=s.index("        for z in(1.42,1.80,2.16):   # shelf behind"); j=s.index("        u=x-h/2\n        while u<x+h/2-.35:"); s=s[:i]+"""        for z in(1.42,1.80,2.16):   # shelf behind
            bx(g,(x,-.10,z-.02),(h,.20,.03),'agedpanel',W)
            if q<.52 or q>=.72: m=max(1,int(round(h/1.1))); [K.put(f'sh{int(k.integers(5))}',W@T((x-h/2+h*(e+.5)/m,-.115,z),s=(h/m*.98,1.,1.))) for e in range(m) if k.random()<.93]
"""+s[j:]
# the street itself
sub("def street(g,fine,a,b,w=8.,","def street(g,K,fine,a,b,w=8.,")
sub("fine,np.random.default_rng(r.integers(1<<30)),wd is CLOTH)","fine,np.random.default_rng(r.integers(1<<30)),wd is CLOTH,K=K)")
i=s.index("            for x in np.arange(1.1,l-.6,1.55): zb="); j=s.index("            [bx(g,(x,.42,low-.16)"); s=s[:i]+"            [K.put('lamp',W@T((x,-.55,low-.50-.12*(int(x*7)%3)))) for x in np.arange(1.1,l-.6,1.55)]; bx(g,(l/2,-.55,low+.04),(l-.4,.03,.03),'postgrey',W)\n"+s[j:]
sub("disc(g,V,0,0,0,.42,.10,m_,14)","disc(g,V,0,0,0,.42,.10,m_,12)")
sub("S=H.Scene(); [street(S.g('b'),fine,**w) for w in ways]; out.append(S)","S=H.Scene(); K=Shop(S); [street(S.g('b'),K,fine,**w) for w in ways]; K.done(); out.append(S)")
# food counters
i=s.index("def pan(m,x,y,z,r,mat,fine"); j=s.index("def counter(v,fine):")
s=s[:i]+'''def pan(m,x,y,z,r,mat,fine,h=.10,metal='satinsteel'):
    n=22 if fine else 6; turned(m,[(r*.80,0),(r*.97,h*.8),(r,h),(r*.965,h*1.03),(r*.93,h*.74)],n,metal,c=(x,y,z))
    if fine: dome(m,(x,y,z+h*.66),r*.91,r*.91,h*.42,mat,np.random.default_rng(int(abs(x)*97)+int(r*1000)),18,4,.10)
    else: turned(m,[(r*.95,h*.72),(0,h*.80)],n,mat,c=(x,y,z))
def pot(m,x,y,z,r,h,fine,lidded=True):
    n=22 if fine else 6; turned(m,[(r*.94,0),(r,.03*h),(r,.94*h),(r*1.035,.97*h),(r*1.035,h),(r*.965,h)],n,'satinsteel',c=(x,y,z))
    if lidded: turned(m,[(r*1.04,h),(r*.96,h*1.05),(r*.50,h*1.13),(.035,h*1.16),(.035,h*1.16),(.030,h*1.21),(.040,h*1.25),(0,h*1.27)],n,'satinsteel',c=(x,y,z))
    else: turned(m,[(r*.965,h),(r*.95,h*.84),(r*.95,h*.84),(0,h*.85)],n,['satinsteel','satinsteel','soupcream'],c=(x,y,z))
    if fine: [stick(m,(x+e*r*1.0,y-.05,z+h*.80),(x+e*r*1.0,y+.05,z+h*.80),.014,'blackmetal',6) for e in(-1,1)]
def bowl(m,x,y,z,r,fine,fill='soupcream',n=18): turned(m,[(.42*r,0),(.46*r,.06*r),(.80*r,.36*r),(r,.74*r),(.95*r,.74*r),(.90*r,.58*r),(0,.58*r)],n if fine else 5,['ricewhite']*5+[fill],c=(x,y,z))
'''+s[j:]
i=s.index("        if k=='jeon':"); j=s.index("    pot(m,-.7,0,.55,.24,.42,fine)")
s=s[:i]+'''        if k=='jeon':
            bx(m,(-.62,s*.98,z+.03),(1.15,.62,.07),'blackmetal'); [cake(m,-.98+.36*(i%3),s*(.84+.28*(i//3)),z+.066,.15,.026,'friedgold' if i%2 else 'ochrepanel',20 if fine else 5) for i in range(6 if fine else 2)]
            for i,(x,n) in enumerate(((.25,7),(.62,5),(1.0,8))): [cake(m,x+r.uniform(-.02,.02),s*.95+r.uniform(-.02,.02),z+.036*j,.16,.036,'ochrepanel' if (i+j)%3==0 else 'friedgold',18,j==n-1) for j in range(n)] if fine else heap(m,x,s*.95,z,'friedgold',.16,.28,5)
        elif k=='gimbap':
            if fine: [rollpile(m,x,s*.95-.15,z,.30,.030,(5,4,3),r) for x in(-1.0,-.66,-.32)]; redpan(m,.45,s*.98,z,.60,.46,r,26); pan(m,1.04,s*.98,z,.22,'friedgold',fine)
            else: [rod(m,(x-.14,s*.95+(j-.5)*.055,z+.03),(x+.14,s*.95+(j-.5)*.055,z+.03),.027,'laverblack',6) for x in(-1.0,-.62,-.24) for j in range(2)]; pan(m,.42,s*.98,z,.29,'sauceglow',fine); pan(m,.98,s*.98,z,.22,'friedgold',fine)
        elif k=='sundae':
            if fine: dish(m,-.66,s*.97,z,.95,.52,.05,'satinsteel'); [coil(m,(x,s*.97,z+zz),R,.036,'bloodsausage',20,8) for x in(-.90,-.46) for R,zz in((.165,.05),(.088,.05),(.126,.112),(.052,.112))]
            else: [rod(m,(-.95+.3*i,s*.95-.17,z+.05),(-.92+.3*i,s*.95+.17,z+.06),.042,'bloodsausage',4) for i in range(3)]
            pan(m,.10,s*.98,z,.20,'liverbrown',fine); pan(m,.58,s*.98,z,.22,'sauceglow',fine); pot(m,1.02,s*.98,z,.20,.26,fine,False)
        elif k=='noodle': pot(m,-.85,s*.95,z,.26,.34,fine); pot(m,-.25,s*.95,z,.24,.30,fine,False); pan(m,.24,s*.98,z,.18,'ricewhite',fine,.07); pan(m,.62,s*.98,z,.17,'packcream',fine,.07); [bowl(m,1.0,s*.95,z+.042*j,.12,fine) for j in range(6 if fine else 1)]
        elif k=='bibim': [pan(m,x,s*(.85+.27*(i%2)),z,.17,c,fine,.08) for i,(x,c) in enumerate(zip(np.linspace(-1.1,1.1,9),('herbgreen','ricewhite','friedgold','liverbrown','herbgreen','sauceglow','packyellow','herbgreen','ricewhite')))]
        else: bx(m,(-.3,s*.98,z+.05),(1.7,.52,.10),'ricewhite'); [dome(m,(x,s*.98,z+.10),.15,.15,.085,c,r,16,4,.14) if fine else heap(m,x,s*.98,z+.10,c,.14,.09) for x,c in((-.95,'packred'),(-.6,'packcream'),(-.2,'ricewhite'),(.2,'liverbrown'))]; pan(m,.9,s*.98,z,.20,'herbgreen',fine)
        if fine: [bowl(m,x+r.uniform(-.1,.1),s*1.36,.89,.085,fine,f_,16) for x,f_ in((-.9,'soupcream'),(-.1,'sauceglow'),(.7,'soupcream'))]; [bottle(m,x,.20,.030,c,'packred',10,s*1.38) for x,c in((-.45,'packred'),(-.36,'liverbrown'),(.3,'ricewhite'))]
'''+s[j:]
sub("bx(m,(.55,.1,.30),(.6,.45,.60),('postred','cleanwhite','blue')[v%3]); bx(m,(.55,.1,.62),(.64,.48,.06),'cleanwhite')","bx(m,(.55,.1,.30),(.6,.45,.60),('packred','ricewhite','packblue')[v%3]); bx(m,(.55,.1,.62),(.64,.48,.06),'ricewhite')")
i=s.index("        for s in(-1,1): zb=1.92+.06*((int(x*10)+v)%3); lathe("); j=s.index("    if fine:\n        for s,t in((-1,FOOD[(v*3)%16])"); s=s[:i]+"        for s in(-1,1): zb=1.92+.06*((int(x*10)+v)%3); lamp(m,(x,s*1.02,zb),16,2.24-zb) if fine else turned(m,[(0,-.11),(.095,0),(.035,.13)],5,'hotbulb',c=(x,s*1.02,zb))\n"+s[j:]
# the east gate: dark brown with cream letters
i=s.index("def eastgate("); j=s.index("EMBLEM={"); E=s[i:j]
for a,b in (("'inkmetal'","'gatebrown'"),("'blackstone' if not fine else 'postdark'","'gatebrown'"),("'postdark'","'gatebrown'"),("'cleanwhite'","'gatecream'"),("'sheetgrey'","'brownsteel'"),("12 if fine else 6,I['ledline']","12 if fine else 6,I['ledline']")): assert a in E,a; E=E.replace(a,b)
s=s[:i]+E+s[j:]
# the round court: shops as in the streets, glazing with close grey ribs seen from below
sub("S=H.Scene(); g=S.g('b'); r=np.random.default_rng(12); N=len(q)","S=H.Scene(); g=S.g('b'); K_=Shop(S); r=np.random.default_rng(12); N=len(q)")
sub("front(g,W,l,3.0,1,np.random.default_rng(j),awn=0,signs=False,unit=4.); pane(g,W,.1,l-.1,.05,2.95,'litwall',y=.012);","stallfront(g,W,l,3.0,1,np.random.default_rng(j+3),False,3.4,K_);")
i=s.index("            for j in range(0,n,1 if fine else 2):\n                v=A_([np.cos(t[j])"); j=s.index("            C=rg(ro+.02,z0-.03); [rod(g,p,v,.10,'skypaint',4)"); k=s.index("            if fine:\n                for j in range(6): v=A_([np.cos(.4+j*np.pi/3)")
s=s[:i]+'''            hz=lambda rr:float(np.interp(-rr,[-ro,-R*.66,-ri],[z0,z0+1.62,z1])); nb=48 if fine else 16
            for j in range(nb):   # ribs under the glass, every other one ends at the middle ring
                x=2*np.pi*j/nb; v=A_([np.cos(x),np.sin(x),0]); E=[ro,R*.66]+([ri] if j%2==0 or not fine else []); big=j%4==0
                for a,b in zip(E[:-1],E[1:]): beam(g,c+v*a+UP*(hz(a)-(.20 if big else .15)),c+v*b+UP*(hz(b)-(.20 if big else .15)),.10 if big else .065,.17 if big else .09,'postgrey'); rod(g,c+v*a+UP*(hz(a)+.03),c+v*b+UP*(hz(b)+.03),.03,'sheetgrey',3)
            for f in(np.linspace(0,1,9) if fine else (0.,.5,1.)): rr=ro+(ri-ro)*f; C=rg(rr,hz(rr)-.14); w_=.075 if f in(0.,1.) else .032; [rod(g,p,v,w_,'postgrey',4) for p,v in zip(C[:-1],C[1:])]; C=rg(rr,hz(rr)+.03); [rod(g,p,v,.026,'sheetgrey',3) for p,v in zip(C[:-1],C[1:])]
            if fine: [rod(g,c+A_([np.cos(x),np.sin(x),0])*ri+UP*(z1+.30),c+UP*(z1+.94),.035,'postgrey',4) for x in np.linspace(0,2*np.pi,13)[:-1]]
'''+s[j:k]+s[k:]
i=s.index("            for a,b in zip(K[:-1],K[1:]):   # lesser rings of the glazing"); j=s.index("            if fine:\n                for j in range(6): v=A_([np.cos(.4+j*np.pi/3)"); s=s[:i]+s[j:]
i=s.index("def shed(g,x,y,w,d,z,hh"); j=s.rindex("        out.append(S)\n",0,i); s=s[:j]+"        K_.done()\n"+s[j:]
open(p,'w').write(s)
