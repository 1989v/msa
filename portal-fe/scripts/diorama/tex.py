import skia, numpy as np, math
from kit import bez,cat
C=dict(noe=(78,122,98),noed=(44,80,62),ha=(24,44,36),gun=(46,70,150),sam=(120,142,190),yang=(116,168,136),jang=(214,104,62),yuk=(232,170,146),seok=(116,36,28),seokd=(74,24,20),hwang=(216,164,74),w=(236,230,214),k=(22,19,18),red=(200,46,36),peach=(246,142,88),cream=(246,208,156))
def col(c,a=255): c=C[c] if isinstance(c,str) else c; return skia.Color(*c,a)
class Cv:
    def __init__(s,W,H,ppm,bg): s.W,s.H,s.p=W,H,ppm; s.s=skia.Surface(max(8,round(W*ppm)),max(8,round(H*ppm))); s.c=s.s.getCanvas(); s.c.clear(col(bg)); s.c.scale(ppm,ppm)
    def fill(s,p,c,a=255): s.c.drawPath(p,skia.Paint(Color=col(c,a),AntiAlias=True))
    def stroke(s,p,c,w,a=255,cap=True): s.c.drawPath(p,skia.Paint(Color=col(c,a),AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeCap=skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join))
    def rect(s,x,y,w,h,c,a=255): s.c.drawRect(skia.Rect.MakeXYWH(x,y,w,h),skia.Paint(Color=col(c,a),AntiAlias=True))
    def circ(s,x,y,r,c,a=255): s.c.drawCircle(x,y,r,skia.Paint(Color=col(c,a),AntiAlias=True))
    def ring(s,x,y,r,c,w): s.c.drawCircle(x,y,r,skia.Paint(Color=col(c),AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=w))
    def save(s,n): s.s.makeImageSnapshot().save(f'tex/{n}.png',skia.kPNG)
def poly(P,close=True):
    p=skia.Path(); p.moveTo(*map(float,P[0])); [p.lineTo(*map(float,q)) for q in P[1:]]; close and p.close(); return p
def petal(x,y,r0,r1,a,w,tip=.0):
    ca,sa=math.cos(a),math.sin(a); f=lambda u,v:(x+u*ca-v*sa,y+u*sa+v*ca)
    p=skia.Path(); p.moveTo(*f(r0,0)); p.cubicTo(*f(r0+(r1-r0)*.35,-w*1.15),*f(r1-(r1-r0)*.05,-w*1.05),*f(r1+tip,0)); p.cubicTo(*f(r1-(r1-r0)*.05,w*1.05),*f(r0+(r1-r0)*.35,w*1.15),*f(r0,0)); p.close(); return p
def flower(c,x,y,r,n,lay,rot=0,ln=.03):
    """lay: list of (rel radius, colour)"""
    for k,(rr,cc) in enumerate(lay):
        for i in range(n):
            a=rot+(i+(k%2)*.5)*2*math.pi/n; p=petal(x,y,0,r*rr,a,r*rr*math.sin(math.pi/n)*1.02); c.fill(p,cc); c.stroke(p,'w',r*ln*1.7); c.stroke(p,'k',r*ln*.5)
            q=petal(x,y,r*rr*.3,r*rr*.8,a,r*rr*math.sin(math.pi/n)*.45); c.fill(q,'w',110)
def scallop(x,H,amp,n=3,m=40):
    y=np.linspace(0,H,m*n); return np.c_[x+amp*np.abs(np.sin(np.pi*y/H*n))**.75+amp*.9*np.sin(np.pi*y/H),y]
def hwi(c,x0,H,cols,step,amp,sg=1,end=None):
    """stacked scalloped colour bands; first listed is nearest the column"""
    for i in range(len(cols)-1,-1,-1):
        P=scallop(0,H,amp); X=x0+sg*(step*(i+1)+P[:,0]); Q=[(x0-sg*.02,0),*zip(X,P[:,1]),(x0-sg*.02,H)]; c.fill(poly(Q),cols[i]); c.stroke(poly(list(zip(X,P[:,1])),False),'w' if cols[i] not in('w','yuk') else 'k',step*.16)
def lotus(c,x,y,r,a0):
    """side-view lotus opening along a0: pale outer petals, red inner petals, drop-shaped heart"""
    for i in (-3,3,-2,2,-1,1,0): p=petal(x,y,0,r*(1.0-.05*abs(i)),a0+i*.47,r*.27); c.fill(p,(212,122,106)); c.stroke(p,'w',r*.055); q=petal(x,y,r*.25,r*(.80-.05*abs(i)),a0+i*.47,r*.12); c.fill(q,(196,64,52))
    for i in (-2,2,-1,1,0): p=petal(x,y,0,r*.62,a0+i*.52,r*.19); c.fill(p,(240,196,170)); c.stroke(p,(150,40,34),r*.03)
    p=petal(x,y,0,r*.46,a0,r*.17); c.fill(p,(178,38,32)); c.stroke(p,'w',r*.05); c.circ(x,y,r*.10,'hwang')
def curls(c,x0,x1,H,seed,cols,n=26):
    r=np.random.default_rng(seed)
    for i in range(n):
        x,y=r.uniform(x0,x1),r.uniform(0,H); R=r.uniform(.028,.05); t=np.linspace(0,2.2*np.pi,24); a=r.random()*6.28; sg=1 if i%2 else -1; P=np.c_[x+R*(1-t/8.5)*np.cos(a+sg*t),y+R*(1-t/8.5)*np.sin(a+sg*t)]; c.stroke(poly(P,False),'w',.013); c.stroke(poly(P,False),cols[i%len(cols)],.0085)
def ogee(H,amp,m=60):
    y=np.linspace(0,1,m); return np.c_[amp*(.62*np.sin(np.pi*y)**.8+.38*np.abs(np.sin(3*np.pi*y))**.8),y*H]
def meoricho(c,x,H,sg,L=1.5,small=False):
    """painted beam end, read off photos 47 and 61: column strips, white lotus roundel, small flower, wide scalloped bands"""
    X=lambda u:x+sg*u; k=L/1.5; R=lambda u,w,cc:c.rect(min(X(u),X(u+w)),0,w,H,cc); a0=0 if sg>0 else math.pi
    bands=[(226,160,60),'w',(70,146,104),'w',(222,104,78),'w',(244,186,166),'w',(120,156,216),'w',(46,72,186),'k']; wd=[.060,.010,.060,.010,.055,.010,.045,.022,.045,.014,.075,.006]; u=.88*k; ed=np.cumsum([0]+wd)*k; O=ogee(H,H*.30)
    for i in range(len(bands)-1,-1,-1): c.fill(poly([(X(0),0)]+[(X(u+ed[i+1]+a),b) for a,b in O]+[(X(0),H)]),bands[i])
    Q=poly([(X(0),0)]+[(X(u+a),b) for a,b in O]+[(X(0),H)]); c.c.save(); c.c.clipPath(Q,True); c.fill(Q,(184,62,50)); xs=sorted((X(0),X(1.15*k))); curls(c,xs[0],xs[1],H,int(H*1000)+(sg>0),[(80,150,112),(226,170,76),(96,128,204),(236,170,150)],int(60*k))
    def roundel(u,v,r,lay,n=12): flower(c,X(u*k),v,r,n,lay,ln=.05)
    for v in(0,H): roundel(.16,v,H*.30,[(1,(70,146,104)),(.74,(226,170,76)),(.44,'seok')],9); roundel(.62,v,H*.36,[(1,(226,170,76)),(.78,(70,146,104)),(.5,(222,104,78))],9)
    roundel(.40,H*.5,H*.58,[(1,(58,86,186)),(.88,(168,176,220)),(.76,(232,150,136)),(.62,(196,60,52))],14); lotus(c,X(.30*k),H*.52,H*.46,a0)
    for i in(-2,-1,0,1,2): p=petal(X(.30*k),H*.52,H*.12,H*.44,a0+i*.50,H*.085); c.fill(p,(242,196,180)); c.stroke(p,(170,44,44),H*.014)
    p=petal(X(.30*k),H*.52,0,H*.30,a0,H*.09); c.fill(p,(190,34,34)); c.stroke(p,'w',H*.02)
    roundel(.80,H*.5,H*.30,[(1,(150,166,216)),(.86,(222,104,78)),(.55,(242,196,176))],8); p=petal(X(.74*k),H*.5,0,H*.24,a0,H*.07); c.fill(p,(190,34,34)); c.stroke(p,'w',H*.016)
    c.c.restore()
    for a,w,cc in((0,.012,'k'),(.012,.050,(66,138,102)),(.062,.012,'k'),(.074,.010,'w'),(.084,.026,(222,104,78)),(.110,.008,'w'),(.118,.030,(70,96,186)),(.148,.010,'w'),(.158,.006,'k')): R(a*k,w*k,cc)
def beam(W,H,name,ppm=420,L=None):
    c=Cv(W,H,ppm,'noe'); L=L or min(1.55,W*.275)
    g=skia.GradientShader.MakeLinear([skia.Point(0,0),skia.Point(0,H)],[col((54,112,86)),col((70,134,104)),col((52,108,84))]); c.c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=g))
    for y,h,cc in((0,.014,'k'),(.012,.040,(122,150,214)),(.046,.010,'w'),(.056,.007,'k'),(H-.082,.007,'k'),(H-.075,.013,'w'),(H-.062,.050,(34,58,190)),(H-.012,.012,'k')): c.rect(0,y,W,h,cc)
    meoricho(c,0,H,1,L); meoricho(c,W,H,-1,L); c.save(name)
def spiral(c,x,y,r,a0,sg,w,cc,out=(26,40,60)):
    t=np.linspace(0,2.6*np.pi,40); P=np.c_[x+r*(1-t/9.5)*np.cos(a0+sg*t),y+r*(1-t/9.5)*np.sin(a0+sg*t)]; p=poly(P,False); c.stroke(p,out,w*1.9); c.stroke(p,cc,w)
def vine(W,H,name,bg=(30,66,108),ppm=520):
    c=Cv(W,H,ppm,bg); r=np.random.default_rng(5); n=round(W/.115)
    for i in range(-1,n+1):
        for row in(0,1):
            x=(i+.5+.5*row)*W/n; y=H*(.36+.32*row)+r.normal()*.006; s=1 if (i+row)%2 else -1; R=H*r.uniform(.13,.17); t=np.linspace(0,2.5*np.pi,30); a=r.random()*6; P=np.c_[x+R*(1-t/9.5)*np.cos(a+s*t),y+R*(1-t/9.5)*np.sin(a+s*t)]; c.stroke(poly(P,False),(110,164,176),.0085); T_=P[0]; c.stroke(poly(bez(T_,T_+[.03,.02*s],T_+[.055,-.02*s],T_+[.09,.01*s]),False),(86,142,150),.007)
            for q in(0,1): c.fill(petal(T_[0]+.02+q*.03,T_[1],0,.032,a+q*1.3,.010),(120,174,150))
    c.rect(0,0,W,.040,(76,150,112)); c.rect(0,.034,W,.008,'k'); c.rect(0,H-.040,W,.007,'k'); c.rect(0,H-.034,W,.034,(214,104,68)); c.save(name)
def dori(W,H,name,mids,ppm=420):
    """outer purlin: green field, blue/white edges, patterned sections."""
    c=Cv(W,H,ppm,(40,88,62))
    for y,h,cc in((0,.060,(48,72,176)),(.045,.010,'w'),(.055,.007,'k'),(H-.082,.007,'k'),(H-.075,.012,'w'),(H-.063,.045,(48,72,176)),(H-.023,.023,'k')): c.rect(0,y,W,h,cc)
    def pat(x,w):
        for sg in(-1,1): hwi(c,x+sg*w/2,H,['seok',(226,170,60),(70,146,104),(222,104,78),(130,158,214),(46,72,180)],.046,H*.10,sg)
        c.rect(x-w/2,0,w,H,(54,86,84)); s=H/2.6
        for i in range(-3,4):
            for j in range(4):
                X=x+(i+(j%2)*.5)*s*1.05; Y=j*s*.86
                if abs(X-x)<w/2-s*.2: flower(c,X,Y,s*.52,6,[(1,[(84,134,104),(92,116,160),(150,70,58)][(i+j)%3]),(.62,['seok','hwang','noed'][(i+j)%3])],ln=.022)
        for sg in(-1,1): c.rect(x+sg*w/2-.012,0,.024,H,'jang')
    for x,w in mids: pat(x,w)
    c.save(name)
def dorend(name,D=.54,ppm=600):
    c=Cv(D,D,ppm,'gun'); r=D/2; c.circ(r,r,r*.95,'w'); c.circ(r,r,r*.88,(34,62,96)); flower(c,r,r,r*.80,8,[(1,'w'),(.62,'sam'),(.4,'w')]); c.circ(r,r,r*.14,'gun'); c.save(name)
def disc(name,n,cols,ppm=1200,D=.2):
    c=Cv(D,D,ppm,(250,226,184)); r=D/2; c.ring(r,r,r*.965,(34,40,34),r*.07)
    for i in range(n): a=i*2*math.pi/n+math.pi/2; c.circ(r+r*.60*math.cos(a),r+r*.60*math.sin(a),r*.262,cols[0]); p=petal(r,r,r*.10,r*.80,a,r*.30*6/n); c.fill(p,cols[0])
    for i in range(n): a=i*2*math.pi/n+math.pi/2; q=petal(r,r,r*.2,r*.72,a,r*.13*6/n); c.fill(q,cols[1]); b=a+math.pi/n; c.stroke(poly([(r+r*.28*math.cos(b),r+r*.28*math.sin(b)),(r+r*.86*math.cos(b),r+r*.86*math.sin(b))],False),(250,214,170),r*.07)
    c.circ(r,r,r*.25,(150,40,30)); c.circ(r,r,r*.18,(226,170,60)); c.save(name)
def sq(name,ppm=1200,D=.14):
    c=Cv(D,D,ppm,(98,182,144)); r=D/2; c.rect(D*.16,D*.16,D*.68,D*.68,(28,60,48))
    for i in range(4): a=i*math.pi/2+math.pi/4; p=petal(r,r,r*.10,r*.56,a,r*.20); c.fill(p,'w')
    for i in range(4): a=i*math.pi/2; c.circ(r+r*.42*math.cos(a),r+r*.42*math.sin(a),r*.075,'w')
    c.circ(r,r,r*.10,'jang'); c.save(name)
def wavy(x,U,amp,n,m=16):
    y=np.linspace(0,U,m*n); return np.c_[x+amp*np.abs(np.sin(np.pi*y/U*n)),y]
def rafter(name,L=3.2,U=.72,ppm=520):
    """u = distance from outer end: flower brocade, scalloped bands, plain green"""
    c=Cv(L,U,ppm,(76,112,80)); r=np.random.default_rng(2); x0=.40; bands=[('w',.008),(214,150,58),('w',.007),(70,146,104),('w',.007),(222,100,72),('w',.007),(244,186,166),('w',.007),(74,98,176),('k',.008)]; x=x0; W=[]
    for b in bands: cc,w=(b if isinstance(b[0],str) else (b,.036)); W.append((x,w,cc)); x+=w
    for x,w,cc in W[::-1]: P=wavy(x+w,U,.030,6); c.fill(poly([(0,0),*map(tuple,P),(0,U)]),cc)
    P=wavy(x0,U,.030,6); q=poly([(0,0),*map(tuple,P),(0,U)]); c.c.save(); c.c.clipPath(q,True); c.fill(q,(118,56,52))
    for i in range(5):
        for j in range(-1,8):
            X,Y=.045+i*.090,(j+(i%2)*.5)*U/7; flower(c,X,Y,.046,6,[(1,[(224,132,112),(104,128,184),(224,132,112)][(i+j)%3]),(.58,['red','hwang'][(i+j)%2])],ln=.05); 
            for a in(0,1,2): c.fill(petal(X+.045,Y,0,.022,a*2.1,.007),(100,154,116))
    c.c.restore(); c.rect(0,0,.012,U,(98,150,116)); c.rect(.012,0,.007,U,'k'); c.save(name)
def buy(name,L=1.4,U=.52,ppm=700,w=.115,h=.145):
    """v: 0-w underside (striped), then side, top, side"""
    c=Cv(L,U,ppm,(60,90,68)); u0=.36
    for y,hh,cc in((0,.008,'k'),(.008,.026,'red'),(.034,.014,'peach'),(.048,.019,'cream'),(.067,.014,'peach'),(.081,.026,'red'),(.107,.008,'k')): c.rect(u0-.1,y,L,hh,cc)
    for y in(w,w*2+h*2-.030): c.rect(u0-.1,y,L,.030,(82,92,138)); c.rect(u0-.1,y+(.030 if y==w else -.004),L,.005,'w')
    zig=lambda x,cc,ww:c.fill(poly([(x,-.01),(x+.045,w/2),(x,w),(x+.05,w+h*.5),(x,w+h),(x+.045,w*1.5+h),(x,2*w+h),(x+.05,2*w+h*1.5),(x,U+.01),(x+ww,U+.01),(x+ww+.05,2*w+h*1.5),(x+ww,2*w+h),(x+ww+.045,w*1.5+h),(x+ww,w+h),(x+ww+.05,w+h*.5),(x+ww,w),(x+ww+.045,w/2),(x+ww,-.01)]),cc)
    c.rect(0,0,.14,U,(110,128,166)); c.rect(0,0,.026,U,(104,160,130)); c.rect(.026,0,.006,U,'k')
    for y in(w/2,w+h/2,1.5*w+h,2*w+1.5*h):
        for a in(-1,0,1): c.stroke(poly(bez((.045,y+a*.032),(.075,y+a*.032-.02),(.10,y+a*.032+.02),(.125,y+a*.032)),False),'w',.007)
    x=.115
    for cc,ww in(('w',.007),((92,150,110),.030),('w',.007),((206,160,76),.034),('w',.007),((214,110,64),.036),('w',.012),((130,150,196),.028),((60,80,140),.022),('k',.007)): zig(x,cc,ww+.002); x+=ww
    c.save(name)
def gaepan(name,P=.36,ppm=600,L=.72):
    """boarding between flying rafters: green with a round medallion near the outer end"""
    c=Cv(P,L,ppm,(72,100,74)); y=.17; c.circ(P/2,y,.092,'k'); c.circ(P/2,y,.086,(98,150,116)); c.circ(P/2,y,.070,(34,44,84)); flower(c,P/2,y,.062,4,[(1,(214,150,80)),(.62,'red')],ln=.05); c.circ(P/2,y,.012,'w'); c.save(name)
def chak(name,P=.36,H=.13,ppm=900):
    c=Cv(P,H,ppm,(62,90,66)); flower(c,P/2,H*.55,H*.52,8,[(1,(170,44,32)),(.6,(206,86,60))],ln=.02)
    c.save(name)
def chunyeo(name,W=.30,ppm=700):
    c=Cv(.5,W,ppm,'seokd')
    for y,h,cc in((.0,.026,(78,92,150)),(.026,.052,(196,34,34)),(.078,.062,(246,128,74)),(.140,.007,(252,196,140)),(.147,.006,(255,240,206)),(.153,.007,(252,196,140)),(.160,.062,(246,128,74)),(.222,.052,(196,34,34)),(.274,.026,(78,92,150))): c.rect(0,y,.5,h,cc)
    c.save(name)
def chunside(name,W=.50,ppm=700):
    """side of the hip rafter: coral edge, white line, blue band, dark green face"""
    c=Cv(.5,W,ppm,(34,66,50))
    for y,h,cc in((.0,.030,(196,34,34)),(.030,.050,(238,120,70)),(.080,.010,(250,236,206)),(.090,.075,(40,64,170)),(.165,.010,(150,170,216)),(.175,.008,'k')): c.rect(0,W-y-h,.5,h,cc)
    c.save(name)
def palm(name,D=.3,ppm=900):
    c=Cv(D,D,ppm,(20,30,28)); c.stroke(poly([(.01,.01),(D-.01,.01),(D-.01,D-.01),(.01,D-.01)]),'yang',.022)
    for i in range(9): p=petal(D/2,D*.55,.02,.115,-math.pi/2+(i-4)*.62,.016); c.fill(p,'w')
    c.circ(D/2,D*.55,.016,'w'); c.save(name)
def signfr(name,W=1.2,H=.28,ppm=700):
    c=Cv(W,H,ppm,(84,34,40)); r=np.random.default_rng(4)
    for i in range(190): x,y=r.random()*W,r.random()*H; flower(c,x,y,r.uniform(.014,.034),6,[(1,[(60,70,150),(60,110,96),(150,64,70),(40,44,120),(140,56,40)][i%5]),(.55,['jang','hwang','seok',(120,130,190)][i%4])],ln=.012)
    c.save(name)
def pobyeok(name,W=.92,H=.62,ppm=900):
    """panel between brackets: green lotus mound under an orange cusped line"""
    c=Cv(W,H,ppm,(92,30,22)); m=W/2; Y=lambda v:H-v
    def mound(k):
        h=bez((0,0),(.02,.10),(.10,.10),(.12,.20),n=10)*[1,1]; a=[(m-k*.36,Y(0))]+[(m-k*(.36-x),Y(k*y)) for x,y in h]+[(m-k*.15,Y(k*.24)),(m-k*.13,Y(k*.33)),(m-k*.05,Y(k*.38)),(m-k*.045,Y(k*.45)),(m,Y(k*.52))]
        return poly(a+[(2*m-x,y) for x,y in a[::-1]])
    for k,cc in((1.08,'k'),(1.05,(196,120,96)),(1.0,(150,56,40)),(.93,'yang'),(.90,(24,70,60)),(.84,'yang'),(.81,'noed')): c.fill(mound(k),cc)
    for i,a in enumerate(np.linspace(-1.25,1.25,7)): p=petal(m,Y(.0),.03,.27+.05*(i==3),-math.pi/2+a*.8,.042); c.fill(p,'yang' if i%2 else 'noe'); c.stroke(p,'w',.008)
    for i,a in enumerate((-.45,0,.45)): p=petal(m,Y(.02),.0,.18,-math.pi/2+a,.04); c.fill(p,(96,170,136)); c.stroke(p,(200,206,190),.006); q=petal(m,Y(.02),.02,.13,-math.pi/2+a,.018); c.fill(q,'noed')
    p=petal(m,Y(.33),0,.11,-math.pi/2,.028); c.fill(p,'jang'); c.stroke(p,'w',.007); c.save(name)
def prof_tex(name,P,body,ppm=700,pad=.02,style='vine',tip=None,seed=1):
    """bracket side painting. vine: near-black green with a pale green line and scrolls; band: outlined arm."""
    import cv2
    P=np.asarray(P); lo=P.min(0)-pad; hi=P.max(0)+pad; W,H=hi-lo; Q=np.c_[P[:,0]-lo[0],hi[1]-P[:,1]]; p=poly(Q); r=np.random.default_rng(seed)
    if style=='vine':
        c=Cv(W,H,ppm,(32,44,36)); c.c.save(); c.c.clipPath(p,True); c.stroke(p,(196,104,72),.012); c.stroke(p,(32,44,36),.004)
        m=np.zeros((int(H*400)+2,int(W*400)+2),np.uint8); cv2.fillPoly(m,[(Q*400).astype(np.int32)],255); D=cv2.distanceTransform(m,cv2.DIST_L2,5)/400
        q=poly(Q); c.stroke(q,(88,138,106),.034); c.stroke(q,(32,44,36),.022); c.stroke(q,(190,100,70),.008)
        D2=D.copy(); pts=[]
        for _ in range(60):
            y,x=np.unravel_index(D2.argmax(),D2.shape); d=D2[y,x]
            if d<.030: break
            pts.append((x/400,y/400,min(d*.74,.066))); yy,xx=np.ogrid[:D2.shape[0],:D2.shape[1]]; D2=np.minimum(D2,np.maximum(np.hypot(xx-x,yy-y)/400-min(d*.8,.07),0))
        for i,(x,y,R) in enumerate(pts):
            s=1 if i%2 else -1; t=np.linspace(0,2.7*np.pi,36); a=r.random()*6.28; S=np.c_[x+R*(1-t/9.6)*np.cos(a+s*t),y+R*(1-t/9.6)*np.sin(a+s*t)]; c.stroke(poly(S,False),(84,136,102),.0085)
            for q_ in(0,1,2): c.fill(petal(S[0,0],S[0,1],0,R*.55,a+s*(.9+q_*.6),.008),(104,152,116))
    else:
        c=Cv(W,H,ppm,body); c.c.save(); c.c.clipPath(p,True); c.fill(p,(30,66,54))
        for w,cc in((.104,(52,78,176)),(.060,(168,190,222)),(.046,(18,26,34)),(.032,(74,142,112)),(.010,(20,28,28))): c.stroke(p,cc,w)
    c.c.restore(); c.save(name); return dict(lo=lo.tolist(),size=[float(W),float(H)])
def tong(name,ppm=1100,L=.5):
    """underside stripe of the bracket tongues; v across the thickness (0..1 -> .135 m)"""
    H=.135; c=Cv(L,H,ppm,(110,30,24))
    for y,h,cc in((.006,.024,(176,44,36)),(.028,.030,(232,104,70)),(.054,.027,(248,176,136)),(.077,.030,(232,104,70)),(.105,.024,(176,44,36))): c.rect(0,y,L,h,cc)
    c.save(name)
def soro(name,ppm=900,W=.2,H=.1):
    c=Cv(W,H,ppm,(96,168,130)); c.rect(.012,.012,W-.024,H-.024,'k'); c.rect(.015,.015,W-.03,H-.03,(34,84,62)); c.rect(.02,H*.46,W-.04,.006,(70,130,100)); c.save(name)
def judu(name,ppm=700,W=.46,H=.2):
    c=Cv(W,H,ppm,(84,160,120)); c.rect(.018,.016,W-.036,H-.034,'k'); c.rect(.022,.020,W-.044,H-.042,(36,62,176)); c.rect(.030,H*.42,W-.06,.006,(96,126,206)); c.save(name)
def pyend(name,ppm=900,W=.48,H=.34):
    """end grain of the wall plate: white arabesque on navy inside a green border"""
    c=Cv(W,H,ppm,(84,160,120)); c.rect(.028,.028,W-.056,H-.056,'k'); c.rect(.034,.034,W-.068,H-.068,(38,52,120))
    for sg in(-1,1):
        for k,(r,x) in enumerate(((.062,.075),(.050,.150))):
            t=np.linspace(0,2.3*np.pi,30); P=np.c_[W/2+sg*(x+r*(1-t/9)*np.cos(t+k)),H/2+(1-2*(k%2))*r*(1-t/9)*np.sin(t+k)]; c.stroke(poly(P,False),(222,224,232),.011)
            for a_ in range(4): c.fill(petal(W/2+sg*x,H/2,.03,.085,a_*1.57+k*.7,.012),(222,224,232))
    for a_ in range(8): c.fill(petal(W/2,H/2,.0,.060,a_*math.pi/4,.013),'w')
    c.save(name)
def tip(name,ppm=1100,L=.4,H=.135):
    c=Cv(L,H,ppm,(214,224,200)); r=np.random.default_rng(6)
    for i in range(22): x,y=r.random()*L,r.uniform(.02,H-.02); t=np.linspace(0,1.7*np.pi,14); a=r.random()*6; c.stroke(poly(np.c_[x+.016*np.cos(a+t),y+.016*np.sin(a+t)],False),(70,104,80),.0065)
    for y in(0,H-.014): c.rect(0,y,L,.014,(60,96,72))
    c.save(name)
def blur(a,s):
    from scipy.ndimage import gaussian_filter; return gaussian_filter(a,s)
def height(name,W,H,ppm,draw,soft=(6,2)):
    c=Cv(W,H,ppm,(0,0,0)); draw(c); a=np.asarray(c.s.makeImageSnapshot().toarray())[...,0].astype(float)/255
    h=.55*blur(a,soft[0])+.45*blur(a,soft[1]); h=h/h.max(); import cv2; cv2.imwrite(f'tex/{name}.png',(h*65535).astype(np.uint16))
def scroll(W,H):
    def d(c):
        n=max(3,round(W/(H*1.1))); k=W/n
        for i in range(n):
            x=(i+.5)*k; s=1 if i%2 else -1
            c.stroke(poly(bez((x-k/2,H/2),(x-k*.2,H/2+s*H*.42),(x+k*.2,H/2+s*H*.42),(x+k/2,H/2),n=16),False),(255,)*3,H*.11)
            t=np.linspace(0,2.4*np.pi,40); r=H*.30*(1-t/9.5); c.stroke(poly(np.c_[x+r*np.cos(s*1.2+s*t),H/2-s*H*.06+r*np.sin(s*1.2+s*t)],False),(255,)*3,H*.09)
            for a in(0,1,2): c.fill(petal(x+k*.42,H/2+s*H*.2,0,H*.24,s*(.5+a*.8),H*.06),(230,)*3)
        c.stroke(poly([(0,0),(W,0),(W,H),(0,H)]),(200,)*3,H*.10)
    return d
def phoenix(W,H):
    def d(c):
        w=(255,)*3; c.stroke(poly([(.02,.02),(W-.02,.02),(W-.02,H-.02),(.02,H-.02)]),(200,)*3,.05)
        F=lambda n,a:[(W/2+a*(1-.10*abs(math.cos(n*t)))*W*.42*math.copysign(abs(math.cos(t))**.7,math.cos(t)),H/2+a*(1-.10*abs(math.cos(n*t)))*H*.42*math.copysign(abs(math.sin(t))**.7,math.sin(t))) for t in np.linspace(0,2*np.pi,160)]
        c.stroke(poly(F(3,1)),w,.028); c.stroke(poly(F(3,.9)),(180,)*3,.014)
        for s in(-1,1):   # two birds circling
            X=lambda u,v:(W/2+s*u,H/2+s*v)
            c.stroke(poly([X(*p) for p in bez((.02,-.20),(.17,-.24),(.20,-.02),(.05,.06),n=20)],False),w,.052)
            for a in range(6): c.fill(petal(*X(.10,-.13),.0,.20,(0 if s>0 else math.pi)+(-.9+a*.32),.022),w)
            for a in range(4): c.stroke(poly([X(*p) for p in bez((.06,.05),(-.02+a*.05,.18),(-.14+a*.05,.20),(-.24+a*.08,.10+a*.05),n=16)],False),(235,)*3,.017)
            c.circ(*X(.015,-.215),.03,w); c.stroke(poly([X(0,-.215),X(-.045,-.195)],False),w,.014)
        for x,y in((-.3,-.28),(.3,.28),(-.28,.05),(.28,-.05),(0,.32),(0,-.33)): 
            for k in(-1,0,1): c.circ(W/2+x+k*.035,H/2+y+abs(k)*.012,.026,(210,)*3)
    return d
def roofdisc(D=.18):
    def d(c):
        r=D/2; c.circ(r,r,r,(190,)*3); c.circ(r,r,r*.80,(70,)*3); c.ring(r,r,r*.88,(255,)*3,r*.14)
        for i in range(8): c.fill(petal(r,r,r*.1,r*.7,i*math.pi/4,r*.2),(230,)*3)
        c.circ(r,r,r*.17,(255,)*3)
    return d
def build():
    for i,W in enumerate((4.65,5.78,6.23)): beam(W,.45,f'chang{i}'); 
    for i,W in enumerate((3.65,2.88)): beam(W,.45,f'chang{i+3}')   # upper corner / short side bays
    vine(2.4,.33,'pyeong'); dorend('dorend'); tong('tongue'); tip('tip')
    for nm,W,mids in(('dori0',5.27,[(.0,1.0),(5.27,1.0)]),('dori1',6.40,[(0,1.0),(3.2,.9),(6.4,1.0)]),('dori2',6.85,[(0,1.0),(3.42,.9),(6.85,1.0)]),('dori3',3.5,[(0,.9),(3.5,.9)]),('dori4',3.8,[(0,.8),(3.8,.8)])): dori(W,.56,nm,mids)
    soro('soro'); judu('judu'); pyend('pyend'); disc('raf_end',8,((212,62,34),(232,96,54))); sq('buy_end'); rafter('raf'); buy('buy'); gaepan('gaepan'); chak('chak'); chunyeo('chunyeo'); chunside('chunside'); palm('palm'); signfr('signfr'); pobyeok('pobyeok')
    height('h_scroll',.78,.21,1300,scroll(.78,.21)); height('h_phoenix',.88,1.25,900,phoenix(.88,1.25),(9,3)); height('h_disc',.18,.18,2600,roofdisc(),(9,3))
if __name__=='__main__': build()
