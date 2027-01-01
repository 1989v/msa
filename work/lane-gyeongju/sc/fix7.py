import sys,os; sys.path.insert(0,os.environ['S']+'/sc'); from hit import hit
h=lambda *p:[float(v) for v in hit('c41',*p)[:2]]
hatch=[h(*p) for p in [(487,536),(508,533),(545,562),(545,588),(478,592),(500,570),(508,552)]]; z2=[h(*p) for p in [(616,574),(640,592),(665,611)]]
park=[h(*p) for p in [(655,612),(700,598),(800,632),(745,662),(680,664)]]; print('hatch',hatch); print('z2',z2); print('park',park)
f=os.environ['S']+'/sc/sc.py'; t=open(f).read()
t=t.replace("zz([(372.5,397.),(379.,391.5),(385.,386.)],.12),3.6])","zz([(372.5,397.),(379.,391.5),(385.,386.)],.12),3.6]); HT=Polygon(%r).buffer(0); pr.append(['solid',zz(list(HT.exterior.coords),.12),.14,'yellow']); [pr.append(['solid',zz(g.coords,.12),.13,'yellow']) for k in np.arange(320,460,1.9) for g in [LineString([(330,k),(420,k-45)]).intersection(HT)] if g.geom_type=='LineString' and g.length>.8]; pr.append(['zebra',zz(%r,.12),3.4])"%([[round(a,2),round(b,2)] for a,b in hatch],[[round(a,2),round(b,2)] for a,b in z2]),1)
t=t.replace("shr=[[q,n//2+1","shr.append([r2(Polygon(area('1550837842')).buffer(0).buffer(-1.5).intersection(Polygon([(440,300),(640,300),(640,480),(440,480)])).buffer(-.1).simplify(.5).exterior.coords[:-1]),1500,.34,'broadleaved',1.6]); shr.append([[[408,392],[440,402],[470,410],[500,420],[486,436],[462,446],[440,462],[420,440]],500,.4,'broadleaved',1.6])\nshr=[[q,n//2+1",1)
open(f,'w').write(t)
