import os
R=os.path.expanduser('~/IdeaProjects/msa-diorama-jeju/portal-fe/')
def sub(f,*prs):
    s=open(R+f).read()
    for a,b in prs: assert s.count(a)==1,(f,s.count(a),a[:90]); s=s.replace(a,b)
    open(R+f,'w').write(s)
# the hour of the opening view can be given by the place
sub('scripts/diorama/pack.py',("**({'deep':D['spec']['deep']} if D['spec'].get('deep') else {}),","**({k_:D['spec'][k_] for k_ in('deep','hour') if D['spec'].get(k_)}),"))
sub('scripts/diorama/pack.mjs',("  const g = await sharp(`${work}/${id}/ground.png`)","  const hour = H.hour ?? openingHour(H.view); delete H.hour; // a place may name the hour its photographs were taken\n  const g = await sharp(`${work}/${id}/ground.png`)"),("hours[id] = openingHour(H.view);","hours[id] = hour;"))
sub('src/pages/place/tour3d/diorama/surface.glsl.ts',("if(a<.45+.22*e) discard;","if(vQ.x<0.) a+=.17*(1.-e*e); if(a<.45+.22*e) discard;"),("// froth on the water, ragged towards both edges","// froth on the water, ragged towards both edges; a negative x keeps the middle of the belt whole"))
sub('scripts/diorama/coast.py',("u=s%90\n","u=0*s-1\n"))
p=os.path.expanduser('~/.cache/msa-diorama/lane-jeju/gen_ud.py'); s=open(p).read()
def one(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
one("[-66,-452],[-60,-470],[-46,-472],[-30,-462]","[-66,-452],[-63,-468],[-68,-482],[-70,-497],[-56,-500],[-40,-482],[-30,-462]")
one("(-60,-470,-1.),(-60,-395,8)","(-63,-468,-1.),(-68,-482,-1.),(-70,-497,-1.),(-57,-484,4.),(-58,-497,4.5),(-46,-482,7),(-60,-395,8)")
one("[-62,-474],[-48,-470]","[-66,-476],[-68,-494],[-50,-486],[-48,-470]")
one("[-67,-454],[-61,-469]],.9,","[-67,-454],[-64,-468],[-69,-482]],1.5,")
one("[-112,-475]],1.5,","[-112,-475]],3.0,")
one("foam=[FR,1.5,","foam=[FR,3.4,"); one("lace=1.5,","lace=2.0,")
one("SK=SK if SK.geom_type=='Polygon'","SK=SK.union(LineString(f[288:424]).buffer(5.)).difference(hull.buffer(-6.)).buffer(1.).buffer(-1.).simplify(.3); SK=SK if SK.geom_type=='Polygon'")
one("bare=(9+ROCK","bare=(9+9*HEAD+ROCK"); one("mt*(1-HEAD)+.22*HEAD","mt*(1-HEAD)+.12*HEAD")
one("front=44,","front=44,hour=15,")
one("POND=land.ring(","""CAP=hull.buffer(-5.).intersection(Polygon([(-60,-600),(200,-600),(200,-486),(-60,-486)])); CAP=CAP if CAP.geom_type=='Polygon' else max(CAP.geoms,key=lambda g:g.area); ct=[(x,y,float(rel.at(x,y))-sea-.9) for x in range(-60,201,9) for y in range(-580,-483,9) if CAP.buffer(-9).contains(Point(x,y))]+[(*(f[i]+n[i]*(fo[i]+1.)),top[i]-sea-1.4) for i in range(300,424,3)]; print('cap',round(CAP.area),len(ct))
put(sid,0,0,dict(id='udo-cap',name='',make='talus',z=0,r=60,keep=1,clear=False,note='남쪽 곶의 맨바위 윗면. 높이는 30 m 표고 자료',args=dict(ring=np.array(CAP.exterior.coords).round(1).tolist()[:-1],tops=h_([(round(float(a),1),round(float(b_),1),c_) for a,b_,c_ in ct]),cell=4.5,rough=.12,seed=7)))
POND=land.ring(""")
open(p,'w').write(s)
