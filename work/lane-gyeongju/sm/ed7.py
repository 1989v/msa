import os,re
D='../../src/pages/place/tour3d/diorama/'
def edit(f,E):
    s=open(f).read()
    for a,b,*n in E: n=n[0] if n else 1; assert s.count(a)==n,(f,s.count(a),a[:90]); s=s.replace(a,b)
    open(f,'w').write(s)
edit(D+'palette.ts',[("awnnavy: [22, 44, 148]","awnnavy: [15, 29, 112]"),("arcroad: [88, 87, 85]","arcroad: [104, 102, 98]")])
g=open(D+'surface.glsl.ts').read()
i=g.index("  if(vB.y>45.5){ int i=int(r*8.);"); j=g.index("  if(vB.y>44.5){ gRough=.5;",i)
g=g[:i]+"""  if(vB.y>46.5) return r<.5?c:L(vec3(104.,38.,98.));
  if(vB.y>45.5){ int i=int(r*8.); if(i==7){ gRough=.06; gMirror=.34; return L(vec3(20.,25.,30.)); } c=L(i==0?vec3(228.,229.,227.):i==1?vec3(150.,154.,158.):i==2?vec3(66.,69.,74.):i==3?vec3(30.,31.,35.):i==4?vec3(38.,52.,84.):i==5?vec3(138.,30.,32.):vec3(38.,72.,132.)); gRough=.30; gMirror=.14; gCoat=.05; return c*.92; }
"""+g[j:]
a="float k=texture(uNz,vP.xy*.21).x; return c*mix(.90,1.03,R01(k*.6+n1.x*.4,.34,.62)); }"; assert g.count(a)==1
g=g.replace(a,"float k=texture(uNz,vP.xy*.21).x, up=R01(N.z,-.05,.1); return c*mix(.90,1.03,R01(k*.6+n1.x*.4,.34,.62))*mix(vec3(1.),vec3(.80,.79,.76)*mix(.84,1.,R01(st.y*.6+n0.y*.4,.34,.66)),up); }   // the upper side is weathered")
a="gRough=.62; gH=n2.x*.006;"; assert g.count(a)==1; g=g.replace(a,"gRough=.92; gH=n2.x*.006;")
i=g.index("  float k=vB.y<42.2?1.25:"); j=g.index("\n",i)
g=g[:i]+"""  vec3 day=uSky.g*vec3(1.40,1.02,.77), n=vB.y<42.5?vec3(.055,.046,.032):vB.y<43.5?vec3(.050,.036,.024):vec3(.012); float k=vB.y<42.2?2.05:vB.y<42.5?1.:vB.y<43.5?.80:vB.y<44.5?.30:gN.z<0.?1.55:0.; if(vB.y>45.2&&gN.z<0.) n=mix(vec3(.095,.036,.135),vec3(.026,.021,.052),smoothstep(.2,4.6,vQ.y));
  reflectedLight.indirectDiffuse+=(day*k+uNight*n)*diffuseColor.rgb; }
 if(kq==24&&vB.y>45.5&&vB.y<46.5) reflectedLight.indirectDiffuse=mix(reflectedLight.indirectDiffuse,vec3(dot(reflectedLight.indirectDiffuse,vec3(.3,.59,.11))),.75);
 if(kq==24&&vB.y>46.5&&vB.y<47.5) reflectedLight.indirectDiffuse+=uNight*vec3(.13,.19,.30);"""+g[j:]
a="lit=vB.y>9.5?.09:.05;"; assert g.count(a)==1; g=g.replace(a,"lit=vB.y>9.5&&vB.y<36.5?.09:.05;")
open(D+'surface.glsl.ts','w').write(g)
s=open('seomun.py').read()
i=s.index('def autobody('); j=s.index('def roadcars('); b=s[i:j]; assert b.count("twin(m,V,'bayglass',.5)")==1
b=b.replace("twin(m,V,'bayglass',.5)","twin(m,V,'autopaint',.95)").replace("I['bayglass'],smooth=True,rnd=.5","c,smooth=True,rnd=.95").replace("None,I['bayglass'],.5)","None,c,.95)"); assert 'bayglass' not in b; s=s[:i]+b+s[j:]
open('seomun.py','w').write(s)
edit('seomun.py',[("6,I['postred' if i%2 else 'rosepaint'],c=Q[-1])","6,I['nightlamp'],c=Q[-1],rnd=.2 if i%2 else .8)"),
 ("under=under,tiled=[b for a,b in tiled if a==j])","under=under,tiled={b:c for a,b,c in tiled if a==j})"),("tilefront(g,W,L,low,h,n,fine,r,i+int(h*10)); continue","tilefront(g,W,L,low,h,n,fine,r,tiled[i]); continue"),
 ("tiled: [row, side] of fronts on a main road","tiled: [row, side, number of its board] of fronts on a main road"),
 ("    c,ink=(('yellow','blackmetal'),('blackmetal','cleanwhite'),('cleanwhite','navy'),('boomyellow','maroon'))[seed%4];","    c,ink=(('boardyellow','blackmetal'),('blackmetal','cleanwhite'),('cleanwhite','navy'),('boardyellow','maroon'))[seed%4];"),
 ("a=('discream','postred','discream','awnnavy')[seed%4]","a=('discream','postred','awnnavy','discream')[seed%4]"),
 ("        for x,y,z0,k in at:\n","        for x,y,z0,k,hx,hy in at:\n"),
 ("            if fine: [rod(g,c+[R*np.cos(q),R*np.sin(q),z-.35]","            for s in((-1,-1),(1,-1),(1,1),(-1,1)): e=(R+1.4)*2**-.5; V=c+A_([[e,e,z-.66],[5.02,hx,z-2.5],[5.06,5.06,z-2.26],[hy,5.02,z-2.5]])*[s[0],s[1],1]; twin(g,V[[0,1,2]],'arcwhite',.5); twin(g,V[[0,2,3]],'arcwhite',.5)\n            if fine: [rod(g,c+[R*np.cos(q),R*np.sin(q),z-.35]"),
 ("on four posts\"\"\"","on four posts. at: [x, y, height of the ground, size, half the width of the street along x, and of that along y]; sheets close the corners between the roofs\"\"\"")])
edit(os.environ['S']+'/sm/sm.py',[
 ("args=dict(at=[[*np.round(p-dc,2).tolist(),0.,k] for p,k in((DSE,.92),(DSW,.95),(DNE,1.),(DNW,1.1))])","args=dict(at=[[*np.round(p-dc,2).tolist(),0.,k,a,b] for p,k,a,b in((DSE,.92,3.4,3.4),(DSW,.95,3.4,4.6),(DNE,1.,3.35,3.3),(DNW,1.1,3.3,4.6))])"),
 ("tiled=[[i,1] for i in range(1,8)])","tiled=[[7,1,0],[6,1,1],[5,1,2],[4,1,4],[3,1,3],[2,1,1],[1,1,2]])"),
 ("block('sm-south1',rows[:9]); block('sm-south2',rows[9:])","block('sm-south1',rows[:9],under=6.6); block('sm-south2',rows[9:],under=6.6)")])
