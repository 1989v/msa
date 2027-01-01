import os
R=os.path.expanduser('~/IdeaProjects/msa-diorama-jeju/portal-fe/')
def sub(f,*prs):
    s=open(R+f).read()
    for a,b in prs: assert s.count(a)==1,(f,s.count(a),a[:90]); s=s.replace(a,b)
    open(R+f,'w').write(s)
sub('src/pages/place/tour3d/diorama/surface.glsl.ts',("if(vQ.x<0.) a+=.17*(1.-e*e); if(a<.45+.22*e) discard;","if(a+(vQ.x<0.?.13*(1.-e)*(1.-e):0.)<.45+.22*e) discard;"))
p=os.path.expanduser('~/.cache/msa-diorama/lane-jeju/gen_ud.py'); s=open(p).read()
def one(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
one("CAP=hull.buffer(-5.).intersection(Polygon([(-60,-600),(200,-600),(200,-486),(-60,-486)]));","FACE=unary_union([Polygon([f[i],f[i+1],f[i+1]+n[i+1]*(fo[i+1]+1.5),f[i]+n[i]*(fo[i]+1.5)]).buffer(.3) for i in range(290,440)]); CAP=hull.intersection(Polygon([(-60,-600),(200,-600),(200,-486),(-60,-486)])).difference(FACE).buffer(-1.);")
one("for i in range(300,424,3)]; print('cap'","for i in range(300,424,3) if CAP.buffer(6.).contains(Point(f[i]+n[i]*(fo[i]+1.)))]; print('cap'")
one("for a,b_ in ii]),cell=1.9","for a,b_ in ii]+[(round(float(f[i,0]),1),round(float(f[i,1]),1),2.3) for i in range(288,424,3)]),cell=1.9")
open(p,'w').write(s)
