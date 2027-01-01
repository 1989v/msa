import os,re
S=os.environ['S']
def edit(p,rs):
    t=open(p).read()
    for a,b in rs: assert t.count(a)==1,(p,t.count(a),a[:100]); t=t.replace(a,b)
    open(p,'w').write(t)
edit('islegrounds.py',[("sheet(g,C.difference(bed),lambda P:np.full(len(P),TOP),YARD","sheet(g,C.difference(bed),lambda P:np.full(len(P),TOP+.07),YARD")])
t=open('islegrounds.py').read(); t=t.replace("flat_(sq,'greypaver',TOP-.05)","flat_(sq,'sandpaver',TOP-.05)").replace("flat_(P,'greypaver')","flat_(P,'sandpaver')"); open('islegrounds.py','w').write(t)
edit('lotteworld.py',[
 ("bump(g,W,x,x+4.6,1.2,10.6,.06,'parkdark',y=.5) if not lite else quad(g,W,(x,.4,1.2),(x+4.6,.4,1.2),(x+4.6,.4,10.6),(x,.4,10.6),'parkdark')","bump(g,W,x,x+4.6,6.2,11.4,.06,'parkdark',y=.5) if not lite else quad(g,W,(x,.4,6.2),(x+4.6,.4,6.2),(x+4.6,.4,11.4),(x,.4,11.4),'parkdark')"),
 ("if not ends: arch(W,x,1.,3.2,10.4,1.6)","if not ends: arch(W,x,6.8,3.2,11.8,1.4)"),
 ("; [arch(W,l-3.1-st*i,3.,3.,10.,1.4) for i in range(0,6)]",""";
        if ends:       # street door: three arches between paired columns, a deep opening at the corner by the road, paving in squares
            for i in(2,3,4): arch(W,l-3.1-st*i,5.5,3.3,11.3,1.5)
            quad(g,W,(2.6,-.05,5.5),(l-3.1-st*4-3.6,-.05,5.5),(l-3.1-st*4-3.6,-.05,11.5),(2.6,-.05,11.5),'parksoffit'); raised(g,W,5.6,6.5,5.5,11.7,.3,STONE); quad(g,W,(l-6.,-.05,9.2),(l-4.6,-.05,9.2),(l-4.6,-.05,10.6),(l-6.,-.05,10.6),'parksoffit')
            if not lite:
                for i in(1,2,3,4): [raised(g,W,l-3.1-st*(i+.5)+e*.62-.42,l-3.1-st*(i+.5)+e*.62+.42,5.5,12.1,.75,STONE) for e in(-1,1)]
            g.add(np.array([(0,.1,5.62),(0,-11.5,5.55),(l,-11.5,5.55),(l,.1,5.62)])@W[:3,:3].T+W[:3,3],[[0,1,2,3]],[[(0,0),(0,11.6),(l,11.6),(l,0)]],I['blockpaver'],.5)
            for x in np.arange(1.2,l,5.3): g.add(np.array([(x,.1,5.645),(x,-11.5,5.575),(x+.5,-11.5,5.575),(x+.5,.1,5.645)])@W[:3,:3].T+W[:3,3],[[0,1,2,3]],None,I['darkpaver'],.5)
            for y in(-1.4,-6.7): g.add(np.array([(0,y,5.637+y*.006),(0,y-.5,5.634+y*.006),(l,y-.5,5.634+y*.006),(l,y,5.637+y*.006)])@W[:3,:3].T+W[:3,3],[[0,1,2,3]],None,I['darkpaver'],.5)"""),
 ("box(g,(0,0,0),(.17,.40,.15),0,I['stonepanel']","box(g,(0,0,0),(.17,.357,.15),0,I['darkpaver']"),
 ("for v0,v1,sl in((-23.5,-18.4,1),(-9.6,-4.7,1),(-4.7,.2,-1),(9.4,14.3,1),(14.3,19.2,-1)):","for v0,v1,sl in((-7.5,1.5,1),(13.5,21.2,-1),(21.2,29.,1)):"),
 ("for u in np.arange(-70,72,2.5):","for u in np.arange(-70,72,3.3):"),("a_,b_=ko+ka*(u+1.9*sl)+kn*v0,ko+ka*(u-0*sl)+kn*v1","a_,b_=ko+ka*(u+3.3*sl)+kn*v0,ko+ka*(u-3.3*sl)+kn*v1"),("/np.hypot(*(b_-a_))*.075" if 0 else "m_=np.array([-e_[1],e_[0]])*.075","m_=np.array([-e_[1],e_[0]])*.13")])
# tent: keep the edge up where the hall of cloth begins
t=open('lotteworld.py').read(); i=t.index('def _tent'); print(re.findall(r"G\.append\(.*",t[i:i+3000])[0][:400])
p=S+'/lo/lw.py'; m=open(p).read()
a="hb=Polygon(B['way/26281660']).buffer(0); near=sm((shapely.distance(shapely.points(E,N),hb)-30)/90); low=np.minimum(low,.1+4.4*near);"; assert m.count(a)==1
m=m.replace(a,"""hb=Polygon(B['way/26281660']).buffer(0)
from scipy.spatial import cKDTree
rd=next(json.loads(l.strip().rstrip(',')) for l in open('landmarks.json') if '"id": "lotte-roads"' in l); t_=json.load(open('regions/lotte-tower.json'))['origin']; o_=d['origin']; sh_=np.array([(t_['lon']-o_['lon'])*111320*np.cos(np.radians(o_['lat'])),(t_['lat']-o_['lat'])*110574]); RQ=np.concatenate([np.array(LineString([(a[0],a[1],a[2]) for a in l[3]]).segmentize(6.).coords) for l in rd['args']['lines'] if len(l[3])>1]); RQ[:,:2]+=sh_; D_,J_=cKDTree(RQ[:,:2]).query(np.c_[E.ravel(),N.ravel()],k=10); w_=1/(D_**2+20.); rz=((RQ[J_,2]*w_).sum(1)/w_.sum(1)).reshape(E.shape); by=1-sm((D_[:,0].reshape(E.shape)-45)/70); low=low*(1-by)+(rz-.35)*by; by=1-sm((shapely.distance(shapely.points(E,N),Polygon(B['way/73533847']))-4)/22); low=low*(1-by)+np.minimum(low,2.2)*by       # the streets of the map with heights lie on the ground; the open-air stage sits lower""")
m=m.replace("190,5.6,.0,(1.15,1.5))","190,5.6,.0,(1.05,1.4))").replace("70,6.,.0,(1.35,1.75))","70,6.,.0,(1.2,1.55))"); open(p,'w').write(m)
