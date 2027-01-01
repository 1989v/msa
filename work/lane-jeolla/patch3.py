import os
R='~/IdeaProjects/msa-diorama-jeolla/portal-fe/'
p=R+'scripts/diorama/yeosuexpo.py'; s=open(p).read()
def sub(a,b):
    global s
    assert s.count(a)>=1,a[:70]; s=s.replace(a,b)
i=s.index('def onewave('); j=s.index('\ndef seacones(')
s=s[:i]+s[i:j].replace("I['gillsteel' if 'gillsteel' in I else 'satinsteel']","I['hullskin']").replace("grid(g,np.stack([R0,R1]),I['satinsteel']","grid(g,np.stack([R0,R1]),I['hullskin']").replace("grid(g,np.stack(R,1),I['satinsteel'],smooth=True,rnd=.45,flip=True)","grid(g,np.stack(R,1),I['hullskin'],smooth=True,rnd=.45,flip=True)")+s[j:]
sub("grid(g,half(-1.1),I['postdark'],smooth=True,rnd=.3)","grid(g,half(-1.1),I['hallpanel'],smooth=True,rnd=.3); [tube(g,[pos(s,t,-1.25) for t in A],.16,'cleanwhite',4) for s in np.arange(3,L,6.5 if fine else 13.)]; [tube(g,[pos(s,t,-1.25) for s in(0.,L)],.09,'cleanwhite',4) for t in A[2:-1:3]]")
sub('''def expofloor(layers):
    """paving laid edge to edge on level ground. layers: [outline, material, holes]"""
    from shapely import segmentize,constrained_delaunay_triangles; from shapely.geometry import Polygon
    S=H.Scene(); g=S.g('b')
    for ring,mat,holes in layers:
        P_=segmentize(Polygon(ring,holes).buffer(0),9.); V=[]; F=[]''','''def expofloor(layers,at=None):
    """paving laid edge to edge on level ground. layers: [outline, material, holes]. at: place of the piece; the plain paving is then ruled with dark joints every nine metres and slanting bands that run on from piece to piece"""
    from shapely import segmentize,constrained_delaunay_triangles; from shapely.geometry import Polygon,box as rect; from shapely.ops import unary_union
    S=H.Scene(); g=S.g('b'); L=[]
    for ring,mat,holes in layers:
        P=Polygon(ring,holes).buffer(0)
        if at is None or mat!='ashpaver': L.append((P,mat)); continue
        d=np.array([.6104,.7921]); n=np.array([-d[1],d[0]]); o=np.asarray(at,float); q=lambda u,v:tuple(d*u+n*v-o); u0,v0=o@d,o@n; W=78.; near=lambda a,step:np.arange(np.floor((a-W)/step)*step,a+W,step)
        J=unary_union([Polygon([q(u-.2,v0-W),q(u+.2,v0-W),q(u+.2,v0+W),q(u-.2,v0+W)]) for u in near(u0,9.)]+[Polygon([q(u0-W,v-.2),q(u0+W,v-.2),q(u0+W,v+.2),q(u0-W,v+.2)]) for v in near(v0,9.)])
        slant=lambda a,w:unary_union([Polygon([q(k+a+(v0-W)*.05,v0-W),q(k+a+w+(v0-W)*.05,v0-W),q(k+a+w+(v0+W)*.05,v0+W),q(k+a+(v0+W)*.05,v0+W)]) for k in near(u0,36.)])
        b=slant(0.,5.); c=slant(13.,1.6); dark=unary_union([J,b]); L+=[(P.intersection(dark),'darkpaver'),(P.intersection(c).difference(dark),'ashstone'),(P.difference(dark).difference(c),'ashpaver')]
    for P,mat in L:
        if P.is_empty: continue
        P_=segmentize(P,9.); V=[]; F=[]''')
open(p,'w').write(s)
p=R+'scripts/diorama/parts.py'; s=open(p).read(); sub("'ashrock','conestone']","'ashrock','conestone','hullskin','darkpaver']"); open(p,'w').write(s)
p=R+'scripts/diorama/pack.py'; s=open(p).read(); sub("'shale','ashpaver','ashstone'","'shale','ashpaver','ashstone','darkpaver'"); open(p,'w').write(s)
p=R+'src/pages/place/tour3d/diorama/palette.ts'; s=open(p).read()
sub("conestone: 24,","conestone: 24, hullskin: 24, darkpaver: 17,"); sub("conestone: 11,","conestone: 11, hullskin: 15, darkpaver: 3,"); sub("conestone: [178, 168, 148],","conestone: [178, 168, 148], hullskin: [166, 168, 168], darkpaver: [92, 94, 96],"); open(p,'w').write(s)
p=os.path.expanduser('~/.cache/msa-diorama/lane-jeolla/ex.py'); s=open(p).read()
a=s.index("JOINT=["); b=s.index("LAY.append((unary_union(JOINT),'slatestone'))\n")+len("LAY.append((unary_union(JOINT),'slatestone'))\n"); s=s[:a]+s[b:]
i=s.index('# ---- paving'); j=s.index('# ---- edges'); s=s[:i]+s[i:j].replace("'slatestone'","'darkpaver'").replace("3.),'wallpale')","3.),'ashstone')").replace("dict(layers=L),note='바닥","dict(layers=L,**(dict(at=[x*100+50,y*100+50]) if any(l[1]=='ashpaver' for l in L) else {})),note='바닥")+s[j:]
sub("rg.uniform(.46,.62),5)","rg.uniform(.70,.84),5)"); sub("rg.uniform(.42,.72),3.4)","rg.uniform(.5,.9),3.8)")
open(p,'w').write(s)
