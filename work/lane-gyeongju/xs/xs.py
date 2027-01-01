"""region and site files of the three towers on the beach: python xs.py (run in scripts/diorama)"""
import sys,os,json,re,numpy as np; sys.path[:0]=['.']
import land; from shapely.geometry import Polygon,LineString,Point; from shapely.ops import unary_union,substring
from supertall import off
SID='tour-2668973'; XS=os.environ['S']+'/xs/'; SS=json.load(open(f'../../public/dioramas/tours/{SID}.json')); o=SS['origin']; R_=450.; ex=json.load(open(os.environ['DIORAMA_OSMX']+f'/{SID}.json')); r2=lambda q:[[round(float(v),2) for v in p] for p in q]
hz=land.Relief(o['lat'],o['lon'],R_); Z0=hz.z0; E=lambda z:round(float(z)-Z0,2)   # heights over the sea -> over the centre of the place
works=[]; EMPTY=[]; SKIP=[]; PINS=[]; HIDE=[]
BL={b['osm'][4:]:np.array(b['ring']).reshape(-1,2)*[1,-1] for b in SS['buildings']}
def ccw(q): q=np.asarray(q,float); q=q[:-1] if np.allclose(q[0],q[-1]) else q; return q if Polygon(q).exterior.is_ccw else q[::-1]
def P0(id,name,make,x,y,z=0.,turn=0.,r=30.,**k): works.append({a:b for a,b in dict(id=id,name=name,make=make,at=[round(float(x),2),round(float(y),2)],turn=round(turn-90,2),clear=False,z=E(z),r=r,beyond=k.pop('beyond',900),**k).items() if b is not None})
exec(open(XS+'rings.py').read())   # L: outlines of the towers
mix=lambda a,b,t:a+(b-a)*t; run=lambda a,b,d:a+(b-a)/np.linalg.norm(b-a)*d
MECH=[[135.5,145.5],[216.,225.5]]; FOOT=5.
def housing(k,top,dz):
    q=L[k]; c=q.mean(0).round(2); q=q-c; n=len(q); B=k=='3'   # B has one corner more than A on the south-east side
    i=dict(se=[5,6,7,8],ne=[14,15,16,17] if B else [13,14,15,16],w=[20,23,0] if B else [19,22,0]); d=dz
    e=[9,10,11,12] if B else [9,10,11,12]; N=[17,18,19,20,22] if B else [16,17,18,19,21]; wi=23 if B else 22
    P=lambda j:q[j%n]
    wline=[q[N[-1]],q[wi],q[0]]; seline=[P(4)*.0+P(5),P(6),P(7),P(8)]; neline=[P(j) for j in i['ne']]
    if B: seline=[P(5),P(6),P(8)]
    st=[dict(q=r2(wline),w=6.4,top=[E(322.5+d),E(321.5+d),E(324+d)],crown=E(307+d),foot=E(306+d)),dict(q=r2(seline),w=6.4,top=[E(top-1.6),E(top-2.),*([E(top-1.6)] if not B else []),E(top-1.)],crown=E(307+d),foot=E(306+d)),dict(q=r2(neline),w=6.2,top=[E(327+d),E(325+d),E(324+d),E(322+d)],crown=E(307+d),foot=E(306+d))]
    zb=[E(FOOT+31),E(305+d)]; gaps=[[E(a),E(b)] for a,b in MECH]
    band=lambda pts,**k:dict(dict(q=r2(pts),z=zb,h=1.05,d=.55,mat='wallpale',gaps=gaps),**k)
    bands=[band([run(q[0],q[wi],1.1),q[0],q[1],q[4],q[5],run(q[5],q[6] if B else q[7],2.2)],gaps=[],h=1.0,d=.5),band([run(q[8],q[7] if not B else q[6],3.),q[8],q[9],mix(q[10],q[11],0.) if 0 else q[e[1]],mix(q[e[1]],q[e[2]],.42)]),band([mix(q[e[1]],q[e[2]],.58),q[e[2]],q[13],run(q[13],q[14],3.)]),band([run(q[N[0]],q[N[0]-1],3.),q[N[0]],q[N[1]],q[N[2]],mix(q[N[2]],q[N[3]],.44)]),band([mix(q[N[2]],q[N[3]],.56),q[N[3]],q[N[4]],run(q[N[4]],q[wi],3.)])]
    a,b=q[N[-1]],q[wi]; LL=np.linalg.norm(b-a); cols=[dict(a=r2([a])[0],b=r2([b])[0],at=[round(LL*u,2) for u in(.20,.56)],w=1.2,h=1.7,side=1.5,z=[E(38.4),E(292+d)],gaps=gaps),dict(a=r2([b])[0],b=r2([q[0]])[0],at=[round(29.4*u,2) for u in(.30,.55)],w=1.1,h=1.6,side=.5,z=[E(38.4),E(292+d)],gaps=gaps)]
    for j,(s,t) in enumerate(((q[5],q[6 if not B else 6]),)): pass
    u=(b-a)/LL; dark=[[*r2([a+u*LL*f,a+u*(LL*f+w)]),E(302.2+d),E(305.+d),'stonepanel'] for f,w in((.24,4.2),(.52,4.2),(.80,2.6))]+[[*r2([b+(q[0]-b)/29.4*18,b+(q[0]-b)/29.4*20.4]),E(302.4+d),E(305.+d),'stonepanel']]
    for za,zb_ in MECH: dark+=[[*r2([a+u*LL*.12,a+u*(LL*.12+4.2)]),E(za+2.6),E(zb_-2.6),'slatepaint'],[*r2([a+u*LL*.46,a+u*(LL*.46+4.2)]),E(za+2.6),E(zb_-2.6),'slatepaint']]
    ne=q[13]; nf=q[14] if not B else q[15]; clad=[dict(a=r2([run(q[13],nf,3.2)])[0],b=r2([nf])[0],z=[E(30),E(309+d)],fh=3.2,cols=3,w=1.1,h=1.5,mat='stonepanel')]
    dk=[(mix(q[1],q[2],1.)),q[3]]; bodies=[dict(q=r2(q),z0=E(FOOT-1),z1=E(306+d),roof='roof_grey')]
    P0('lct-'+k,'엑스더스카이' if 0 else {'2':'엘시티 A동','3':'엘시티 B동'}[k],'bentslabtower',*(c),z=Z0,r=26.,args=dict(body=bodies,slabs_=st,bands=bands,columns=cols,dark=dark,clad=clad,pad=dict(c=r2([(mix(q[wi],q[6],.5)+q[14 if not B else 15])/2*.6+np.array([0.,0.])])[0],z=E(334.5+(-1 if B else 0)),r=5.2,deck=E(306+d)),fh=3.2)); EMPTY.append(r2(off(q+c,4.)))
housing('2',339.1,0.); housing('3',333.1,-1.5)
def landmark():
    q=L['1']; c=np.array([72.3,-81.]); q=q-c; V=np.array([(107.5,-58.4),(76.,-66.),(65.,-52.)])-c; g_=[[E(a),E(b)] for a,b in((140,147),(215,222),(288,296))]; Q=lambda *i:[q[j%49] for j in i]
    south=list(range(42,49))+list(range(0,29)); body=[dict(q=r2(q),z0=E(FOOT-1),z1=E(298),roof='roof_grey',fh=3.5),dict(q=r2(Q(*range(42,49),*range(0,35))),z0=E(298),z1=E(364),roof='roof_grey',fh=3.5),dict(q=r2([*Q(*range(42,49),*range(0,26)),V[1],V[2]]),z0=E(364),z1=E(391),roof='zincsteel',fh=3.5)]
    arc=[q[j] for j in range(42,49)]+[q[0]]; ins=np.linspace(0,1,len(arc))**1.3*4.4; W=[off(arc,-d,False)[j] for j,d in enumerate(ins)]; W[-1]=q[3]-(q[3]-q[2])*.62; tt=np.linspace(0,1,len(W)); topW=[E(405.5+6.1*t**2) for t in tt]
    sea=[q[j] for j in range(12,23)]; ie=np.r_[np.linspace(6.,6.,7),np.linspace(5.,1.5,4)]; Es=[off(sea,-d,False)[j] for j,d in enumerate(ie)]; Es[0]=np.array([Es[1][0],q[12][1]+1.4]); 
    st=[dict(q=r2(W),w=8.6,top=topW,crown=E(391)),dict(q=r2(Es),w=9.,top=[E(405.)]*len(Es),crown=E(391)),dict(q=r2(V),w=1.4,top=[E(403.)]*3,crown=E(391))]
    hot=lambda pts:dict(q=r2(pts),z=[E(41),E(85.5)],fh=3.58,h=1.05,d=1.15); bands=[hot(arc),hot([q[j] for j in range(14,23)])]
    lad=dict(z=[E(33),E(360)],fh=3.5,h=1.2,d=.5,gaps=g_); lad0=dict(lad,h=1.9,gaps=[]); bands+=[dict(q=r2([run(q[2],q[1],1.4),q[2],q[3],q[4]]),**lad0),dict(q=r2([run(q[10],q[9],1.2),q[10],q[12],q[13],q[14],run(q[14],q[15],3.4)]),**lad),dict(q=r2([run(q[22],q[21],3.),q[22],q[24],q[25],run(q[26],q[27],2.)]),**lad)]
    t=(q[3]-q[2])/np.linalg.norm(q[3]-q[2]); nn=np.array([t[1],-t[0]]); m=(q[2]+q[3])/2+t*.6; fin=lambda p,w,z0,z1,d=1.5,mat='wallwhite':dict(at=r2([p-t*w/2+nn*.35])[0],to=r2([p+t*w/2+nn*.35])[0],z=[E(z0),E(z1)],d=d,mat=mat)
    fins=[fin(m,1.7,31,391),fin(m+t*.2,.5,391,411.2),dict(at=r2([q[40]-(q[41]-q[40])/np.linalg.norm(q[41]-q[40])*.3])[0],to=r2([q[40]+(q[41]-q[40])/np.linalg.norm(q[41]-q[40])*.5])[0],z=[E(12),E(301)],d=1.3,mat='wallwhite'),fin(q[2]+t*.35,.7,31,393),fin(q[3]-t*.35,.7,31,411.4)]
    e=(q[25]-q[24])/np.linalg.norm(q[25]-q[24]); fins+=[dict(at=r2([q[25]-e*.8+np.array([.3,0])])[0],to=r2([q[25]+np.array([.3,0])])[0],z=[E(31),E(398)],d=1.6,mat='stonepanel')]
    dark=[[*r2([q[2]+t*1.2,m-t*1.1]),E(361),E(366.6)],[*r2([m+t*1.1,q[3]-t*1.]),E(361),E(366.6)]]
    for a,b in((44,45),(45,46)): dark.append([*r2([mix(q[a],q[b],.2),mix(q[a],q[b],.6)]),E(352.5),E(355.)])
    cl=lambda a,b,z1,n:dict(a=r2([a])[0],b=r2([b])[0],z=[E(24),E(z1)],fh=3.5,cols=n,w=1.0,h=1.45); clad=[cl(q[33],q[34],298.4,4),cl(q[33],mix(q[33],q[34],.99),370.5,4),cl(q[35],q[36],290,4),cl(q[29],q[30],363.5,5),cl(q[27],q[28],352.,4)]
    clad=[clad[1],clad[2],clad[3],clad[4]]
    blocks=[dict(q=r2(ccw([q[32],q[33],q[34],V[2]+[1.,-.6],V[1]+[-1.5,1.6]])),z0=E(364),z1=E(371.5),mat='stonepanel'),dict(q=r2(ccw([q[28],q[29],q[30],q[31],V[1]+[2.6,1.2],mix(V[0],V[1],.35)+[0,1.4]])),z0=E(364),z1=E(367),mat='stonepanel')]
    P0('lct-1','엘시티 랜드마크타워','bentslabtower',*c,z=Z0,r=30.,args=dict(body=body,slabs_=st,bands=bands,columns=[],dark=dark,clad=clad,fins=fins,blocks=blocks,pad=dict(c=r2([np.array([73.5,-84.])-c])[0],z=E(405.5),r=8.2,deck=E(391)),names=[['skydeck',round(float(W[3][0]),1),round(float(W[3][1]),1),E(384)]],fh=3.5)); EMPTY.append(r2(off(q+c,4.)))
landmark()
# ---- the podium
O=Polygon(ccw(BL['1467804490'])).buffer(0); rnd=lambda p,r=3.:p.buffer(-r).buffer(2*r).buffer(-r); big=lambda p:max(getattr(p,'geoms',[p]),key=lambda g:g.area); C0=np.array([0.,-10.])
def ring(p,r=3.,s=.18): p=big(rnd(big(p),r)).simplify(s); return r2(np.array(p.exterior.coords)[:-1]-C0)
T_={k:Polygon(q) for k,q in L.items()}
box_=Polygon([(100,-128),(128.,-83.5),(121,-75),(113,-74),(104,-86),(94,-112)]); front=O.difference(box_.buffer(.1))
T1=front.intersection(O); T2=O.buffer(-3.6).difference(box_); T3=O.buffer(-7.).difference(box_)
low=Polygon([(-140,-40),(-70,-13),(-60,20),(-20,30),(60,140),(-140,140)])
lobe=Polygon([(-66,74),(-78,52),(-76,38),(-66,27),(-50,20),(-32,15),(-20,20),(-10,30),(4,40),(-14,58),(-40,78)]).intersection(O.buffer(-3))
upper=Polygon([(-72,8),(-64,-1),(-52,-8),(-28,-9),(-6,-8),(10,-13),(22,-22),(29,-34),(28,-48),(27,-62),(31,-78),(42,-92),(52,-100),(104,-100),(106,-50),(60,-34),(20,-6),(14,14),(26,30),(-6,44),(-20,30),(-30,8),(-50,14),(-66,20)]).intersection(O.buffer(-2.5))
gard=Polygon([(13,4),(10,-6),(20,-19),(32,-33),(43,-50),(52,-52),(56,-62),(44,-66),(32,-58),(20,-42),(7,-26),(-3,-14),(-6,-3)]).intersection(O.buffer(-.6))
P0('lct-podium','','tierpodium',*C0,z=Z0,r=8.,args=dict(tiers=[
 dict(q=ring(T1,4.),z=E(3.6),layers=[[7.4,'dark'],[.8,'white']],roof='greypaver'),
 dict(q=ring(T2,4.),z=E(11.7),layers=[[2.7,'dark'],[.8,'white']],roof='greypaver'),
 dict(q=ring(T3,4.),z=E(15.1),layers=[[1.5,'dark'],[4.2,'glass'],[.6,'white']],roof='greypaver',par=1.),
 dict(q=ring(lobe,4.),z=E(20.4),layers=[[1.6,'dark'],[4.4,'glass'],[.6,'white']],roof='greypaver',par=.7),
 dict(q=ring(upper,4.),z=E(20.4),layers=[[1.6,'dark'],[4.4,'glass'],[.6,'white']],roof='greypaver',par=.7),
 dict(q=ring(gard,3.),z=E(26.),layers=[[1.2,'dark'],[3.6,'glass'],[.7,'white']],roof='greypaver',par=.6),
 dict(q=ring(box_,1.5),z=E(13.),layers=[[.8,'white'],[22.,'glass'],[1.,'pale']],roof='roof_grey',par=1.),
 dict(q=r2(off(ccw(L['1']),2.2)-C0),z=E(26.),layers=[[1.,'white'],[10.4,'glass'],[1.,'white']],roof='greypaver')],
 columns=[[x-C0[0],y-C0[1],E(3.),E(13.2),.55] for x,y in((101,-125),(110,-111),(118,-98),(125.5,-85),(99,-112),(107,-97))]))
EMPTY.append(r2(np.array(O.buffer(3).simplify(.5).exterior.coords)[:-1])); SKIP+=['way/1467804490','way/780727742','way/789212890','way/842313393']
arcq=lambda c,r,a0,a1,n=14:[(c[0]+r*np.cos(t),c[1]+r*np.sin(t)) for t in np.radians(np.linspace(a0,a1,n))]
def cresc(line,d0,d1): l=np.array(line,float); w=np.sin(np.linspace(0,np.pi,len(l)))**.6; a=np.array([off(l,-(d0),False)[i] for i in range(len(l))]); b=np.array([off(l,-(d0+(d1-d0)*w[i]),False)[i] for i in range(len(l))]); return np.r_[a,b[::-1]]
t3=np.array(big(rnd(T3,4.)).simplify(.3).exterior.coords)[:-1]; t3=t3 if Polygon(t3).exterior.is_ccw else t3[::-1]; ls=LineString(np.r_[t3,t3[:1]]); pr=lambda p:ls.project(Point(p)); a_,b_=sorted((pr((-69,-33)),pr((-26,-88)))); arcp=[ls.interpolate(u).coords[0] for u in np.linspace(a_,b_,22)]
sub=lambda q:r2(np.asarray(q,float)-C0)
pool=cresc(arcp,2.4,9.5); hotel=cresc([(57.5,-53),(59.5,-60),(60.4,-68),(60,-76),(58.4,-84),(55.6,-92)][::-1],0,0) if 0 else None
hp=np.array([(44.5,-54),(45.6,-62),(45.6,-70),(44.6,-78),(42.4,-86)]); hp2=np.array([(41.5,-86),(39.4,-78),(39.6,-70),(41.2,-62),(43.4,-54)])
oval=lambda x,y,a,b,t,n=14:[(x+a*np.cos(u)*np.cos(t)-b*np.sin(u)*np.sin(t),y+a*np.cos(u)*np.sin(t)+b*np.sin(u)*np.cos(t)) for u in np.linspace(0,2*np.pi,n+1)[:-1]]
Z3,Z4,Z5=E(20.5),E(26.35),E(30.95)
beds=[(oval(3,-9,5.2,3.,-1.0),Z5),(oval(9.5,-19,5.,3.,-.9),Z5),(oval(17.5,-29,5.2,3.1,-.95),Z5),(oval(26,-40.5,5.2,3.2,-.95),Z5),(oval(36,-52,5.,3.2,-.8),Z5),(oval(-50,56,9.,5.,.7),Z4),(oval(-34,62,6.,4.,.5),Z4),(oval(-58,38,6.5,4.,.9),Z4),(oval(-12,42,6.,3.4,.6),Z4),
 ([(38,-96),(62,-101.5),(84,-105.5),(84,-108),(62,-104.4),(37,-98.6)],Z3),([(4,-86.5),(30,-93),(30,-95.6),(4,-89)],Z3),([(24,-58),(20,-46),(17.4,-46.8),(21.4,-59)],Z3)]
fr=[(-60,-35),(-52,-22),(-36,-17),(-22,-20),(-14,-32),(-18,-48),(-32,-58),(-48,-58)]
def loop(p,z,k=6): p=np.array(p,float); n=len(p); q=[]
def spline(p,z,n=40):
    p=np.array([*p,p[0]],float); s=np.linspace(0,1,len(p)); from scipy.interpolate import CubicSpline; c=CubicSpline(s,p,bc_type='periodic'); zz=CubicSpline(s,[*z,z[0]],bc_type='periodic'); u=np.linspace(0,1,n); return [[round(float(a-C0[0]),2),round(float(b-C0[1]),2),round(float(h)+Z3,2)] for (a,b),h in zip(c(u),zz(u))]
tubes=[[spline([(-57,-38),(-44,-20),(-24,-24),(-20,-44),(-38,-54)],[6.5,8.5,7,5.5,7.5]),.42,'cleanwhite'],[spline([(-50,-36),(-36,-26),(-28,-38),(-40,-46)],[4.5,3.4,2.4,3.2],30),.55,'cleanwhite'],[spline([(-46,-30),(-32,-30),(-31,-43),(-45,-44)],[5.4,4.4,3.0,1.8],30),.45,'boomyellow'],[[[-57-C0[0],-38-C0[1],Z3+6.6],[-40-C0[0],-36-C0[1],Z3+9.6],[-21-C0[0],-33-C0[1],Z3+6.4]],.40,'cleanwhite'],[[[-44-C0[0],-20-C0[1],Z3+8.4],[-40-C0[0],-36-C0[1],Z3+9.6],[-36-C0[0],-54-C0[1],Z3+7.4]],.40,'cleanwhite']]
for x,y,h in((-57,-38,6.5),(-44,-20,8.4),(-24,-24,7),(-20,-44,5.5),(-38,-54,7.4),(-40,-36,9.5)): tubes.append([[[x-C0[0],y-C0[1],Z3-.1],[x+.8-C0[0],y+.5-C0[1],Z3+h]],.30,'cleanwhite'])
P0('lct-roofs','','terrace',*C0,z=Z0,r=8.,args=dict(beds=[[sub(q),z,.5,.55] for q,z in beds],pools=[[sub(pool),Z3+.12],*[[sub(np.r_[oval(-37,-37,19,13.6,.6,28)[a:a+13],oval(-37,-37,15.6,10.4,.6,28)[a:a+13][::-1]]),Z3+.12,'poolwater'] for a in(1,14)],[sub(np.r_[oval(-37,-37,12.6,8.2,.6,24)[7:19]]),Z3+.14],[sub(np.r_[hp,hp2]),Z4+.1],[sub(oval(-24,43,8,2.6,.65)),Z4+.1],[sub(oval(-66,44,4.6,3.2,.9)),Z4+.1]],
 panels=[[-4-C0[0],-30-C0[1],Z4,-38,6,16]],tubes=tubes,drums=[[-60.5-C0[0],-56.5-C0[1],Z3,4.2,4.6,'cleanwhite']],
 boxes=[*[[x-C0[0],y-C0[1],Z4,3.2,2.2,1.9,-48,'wallpale'] for x,y in((8,-37),(11.5,-41),(15,-45),(18.5,-49),(22,-53))],[14-C0[0],-80-C0[1],Z3,5.5,5.5,6.,-15,'cleanwhite'],[-12.-C0[0],-56.-C0[1],Z3,13,7,3.6,-14,'wallwhite']],
 paved=[[sub([(-9,-64),(12,-66),(13,-77),(-10,-76)]),Z3+.04,'soil'],[sub(oval(-37,-37,22,16,.6,24)),Z3+.03,'granite'],[sub(oval(-37,-37,15,9.9,.6,24)),Z3+.10,'cleanwhite'],[sub([(-24,-62),(-6,-78),(6,-84),(30,-90),(36,-84),(12,-66),(-10,-58)]),Z3+.02,'cleanwhite']]))
exec(open(XS+'around.py').read())
R=dict(name='엘시티',datum=True,origin=dict(lat=o['lat'],lon=o['lon']),skip=SKIP,zones=[r2([(-60,-60),(-58,-60),(-58,-58),(-60,-58)])],style='sa',soil=False,face=0,pins=PINS,yard=[],hedges=[],works=works,halls={})
json.dump(R,open('regions/haeundae.json','w'),ensure_ascii=False); print(len(works),'works',len(json.dumps(R))//1000,'KB','pins',len(PINS))
s=dict(main='lct-1',coast=True,empty=EMPTY,view=VIEW,**SITE)
open(f'sites/{SID}.json','w').write('{\n'+',\n'.join(' '+json.dumps(k)+': '+json.dumps(v,ensure_ascii=False) for k,v in s.items())+'\n}\n')
print('ground',[(p,round(float(hz.at(*p))+Z0,2)) for p in((-83.7,-174.6),(-66.4,116.6))])
