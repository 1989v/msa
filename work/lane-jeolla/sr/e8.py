import re
p='bigbuddha.py'; s=open(p).read()
def R(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:100]); s=s.replace(a,b)
R("def sheet(g,P,mat","""def lay(g,V,F,uv,mat,rnd=.5,smooth=True):
    \"\"\"faces with one uv per point\"\"\"
    uv=np.asarray(uv,float); F=[list(map(int,f)) for f in F]; g.add(V,F,[uv[f] for f in F],I[mat],rnd,smooth)
def plain(m,green):
    \"\"\"one weathering for a whole mesh of bronze\"\"\"
    m.uv=[np.tile([green,0.],(len(u),1)) for u in m.uv]; return m
def sheet(g,P,mat""")
R("g.add(P.reshape(-1,3),F.tolist(),np.asarray(uv,float).reshape(-1,2).tolist(),I[mat],rnd,smooth)","lay(g,P.reshape(-1,3),F.tolist(),np.asarray(uv,float).reshape(-1,2),mat,rnd,smooth)")
R("g.add(V,F.tolist(),np.c_[gr,s].tolist(),I[BR],.5,True)","lay(g,V,F.tolist(),np.c_[gr,s],BR)")
R("g.add(V,[[0,1,2,3]],uv,I[mat],.5)","lay(g,V,[[0,1,2,3]],uv,mat,.5,False)")
R("g.add(np.c_[q,np.full(n,z)],[list(range(n))],q.tolist() if top!=BR else [(green,0.)]*n,I[top],.5)","lay(g,np.c_[q,np.full(n,z)],[list(range(n))],q if top!=BR else [(green,0.)]*n,top,.5,False)")
R("g.add(V,[list(map(int,f)) for f in F],[(green,l+j*.03) for l in L for j in range(n)] if mat==BR else None,I[mat],.5,True)","(lay(g,V,F,[(green,l+j*.03) for l in L for j in range(n)],mat) if mat==BR else g.add(V,[list(map(int,f)) for f in F],None,I[mat],.5,True))")
R("g.add(V,F,[(gr,float(p[0]+p[2])) for p in V],I[BR],.5)","lay(g,V,F,[(gr,float(p[0]+p[2])) for p in V],BR,.5,False)")
R("m.uv=[(4.9,0.)]*len(m.uv) if len(m.uv) else m.uv;","plain(m,4.9);"); R("m.uv=[(3.7,0.)]*len(m.uv);","plain(m,3.7);"); R("m.uv=[(4.12,0.)]*len(m.uv);","plain(m,4.12);")
open(p,'w').write(s)
p='landmarks.py'; s=open(p).read()
if "more('bigbuddha')" not in s: i=s.rindex("more('"); j=s.index('\n',i); s=s[:j+1]+"more('bigbuddha')\n"+s[j+1:]; open(p,'w').write(s)
D='../../src/pages/place/tour3d/diorama/'; p=D+'palette.ts'; s=open(p).read()
if 'rainbronze' not in s: R("wildwood: 42,","wildwood: 42, rainbronze: 11,"); R("wildwood: 9,","wildwood: 9, rainbronze: 7,"); R("wildwood: [56, 70, 42],","wildwood: [56, 70, 42], rainbronze: [92, 104, 107],"); open(p,'w').write(s)
p=D+'surface.glsl.ts'; s=open(p).read()
if 'rainBronze' not in s:
    R("vec3 scarp(vec3 c,vec3 N","""vec3 rainBronze(vec3 c,vec3 N,vec4 n1,vec4 n2,vec2 q){ // bronze that has stood in the rain: slate grey, washed pale in upright streaks, green where the water runs, brown under shelter. q.x: green share, below 0 brown, 4 more where no joints of the casting show; q.y: metres round the body
  float joints=step(q.x,2.4), g=joints>.5?q.x:q.x-4., px=max(fwidth(vP.z),fwidth(q.y)), up=1.-R01(abs(N.z),.45,.90); vec4 a=texture(uNz,vec2(q.y*.27,vP.z*.021)+.13), b=texture(uNz,vec2(q.y*1.35,vP.z*.055)+.41), m=texture(uNz,vP.xy*.19+vP.z*.15);
  c*=mix(.66,1.14,R01(m.x*.55+a.y*.45,.36,.64)); c=mix(c,L(vec3(150.,160.,158.)),R01(b.x*.6+a.z*.4,.53,.70)*.42*up); c=mix(c,L(vec3(52.,58.,62.)),R01(b.z*.55+a.w*.45,.55,.72)*.45*up);
  c=mix(c,L(mix(vec3(84.,146.,130.),vec3(132.,178.,160.),R01(b.y,.4,.7))),clamp(g,0.,1.)*R01(b.y*.35+a.w*.30+m.z*.35+g*.16,.44,.66)*.80); c=mix(c,L(vec3(98.,78.,66.)),clamp(-g,0.,1.)*mix(.55,.95,m.y)); c=mix(c,L(vec3(128.,139.,136.)),R01(N.z,.35,.95)*.34);
  if(joints>.5){ float z=vP.z/1.13+.18*floor(q.y/1.9), j=min(fract(z),1.-fract(z))*1.13, k=q.y/1.9+.37*floor(z), i=min(fract(k),1.-fract(k))*1.9; c=mix(c,L(vec3(148.,158.,156.)),max(1.-R01(j,.006,.018+px),(1.-R01(i,.006,.016+px))*.7)*R01(m.w,.36,.60)*.50*(1.-R01(px,.02,.10))); }
  gH=n2.z*.004; gHs=1.; gRough=.58; return c; }
vec3 scarp(vec3 c,vec3 N"""); R("if(kd==11){ gRough=.5;","if(kd==11&&vB.y>6.5) return rainBronze(c,N,n1,n2,vQ);\n  if(kd==11){ gRough=.5;"); open(p,'w').write(s)
