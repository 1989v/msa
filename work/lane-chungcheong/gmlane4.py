import os,re
R=os.environ['LANE_ROOT']+'/portal-fe/'
p=R+'src/pages/place/tour3d/diorama/surface.glsl.ts'; t=open(p).read()
def line(head,new):
    global t; L=t.split('\n'); i=[k for k,l in enumerate(L) if l.startswith(head)]; assert len(i)==1,(head,i); L[i[0]:i[0]+1]=new.strip('\n').split('\n'); t='\n'.join(L)
line('    if(k>71.25){ float w=texture(uNz,vec2(atan','''
    if(k>71.25){ float w=texture(uNz,m.xy*.13+r*.7+vP.xy*.03).x, b=.5+.5*sin(m.z*6.5+(w-.5)*9.+1.2); c*=mix(.34,1.22,smoothstep(.10,.90,b*.62+.38*smoothstep(-.5,.9,m.z)))*(.95+.10*n2.x); return c*mix(.45,1.,smoothstep(.10,.90,z)); }   // pots and bowls: bands of lit ceiling and dark lane
''')
line('    if(N.z>.5){ vec2 p=vP.xy+m.xy','''
    if(N.z>.5){ vec2 p=vP.xy+m.xy/max(m.z,.25)*1.02; float n=1.-R01(px,.003,.02), w=texture(uNz,p*.19).x*.75+texture(uNz,p*.47+.3).y*.25, b=texture(uNz,vec2(q.x*.35,q.y*9.1)).x, s=texture(uNz,vP.xy*.37+.2).y; c*=(.74+.20*s)*mix(1.,mix(.84,1.14,R01(b,.3,.7)),n); c*=1.+vec3(1.02,.92,.74)*smoothstep(.50,.72,w)*.62; c*=1.-.34*smoothstep(.56,.34,w); c=mix(c,c*vec3(.66,.58,.50),R01(texture(uNz,vP.xy*1.9+.6).z,.62,.72)*.55); return c*low; }   // brushed top: soft pools of the bulbs above it
''')
line('    float n=1.-R01(px,.004,.03), b=texture(uNz,vec2(q.x*8.3','''
    float n=1.-R01(px,.003,.02), b=texture(uNz,vec2(q.x*9.7,q.y*.23)+r).x, g=texture(uNz,vec2(q.x*.62+m.x*.16+r,q.y*.10+.3)).y, d=texture(uNz,vec2(q.x*1.3,q.y*.36)+.4).z, e=abs(fract(q.x/.60+.5)-.5)*.60; c*=mix(1.,mix(.90,1.09,R01(b,.3,.7)),n)*mix(.66,1.26,smoothstep(.34,.68,g)); c*=1.-.62*(1.-smoothstep(.002,.005+px,e)); c=mix(c,c*vec3(.78,.69,.58),R01(d,.56,.72)*.5); return c*low; }   // front sheets: upright streaks of what stands across the lane, drips, a seam each .6 m
''')
line('  if(k<73.5){ bool flat_','''
  if(k<73.5){ bool flat_=abs(N.z)>.45; vec2 p=flat_?vP.xy:vec2(vP.x-vP.y,vP.z*.8); vec4 a=texture(uNz,p*.11), b=texture(uNz,p*vec2(.23,1.15)+a.xy*.12), d=texture(uNz,p*vec2(1.31,.27)+.4+a.yx*.12); float f=1.-R01(px,.01,.07), cr=1.-smoothstep(.0,.030,abs(b.x-.5)), c2=1.-smoothstep(.0,.030,abs(d.y-.5)); c*=mix(.80,1.10,R01(a.x*.6+b.y*.4,.34,.66))*mix(.94,1.05,R01(d.x,.35,.65)); c*=1.+(.13*c2-.15*cr)*f; c=mix(c,c*vec3(.88,.78,.62),R01(a.z*.7+b.z*.3,.56,.70)*.5); if(N.z>.2) c*=.80; return c; }   // sheets of clear plastic gone dull, in long folds
''')
line('  if(k<76.5){ vec3 v=','''
  if(k<76.5){ vec3 v=normalize(cameraPosition-vec3(vP.x,vP.z,-vP.y)); vec2 p=q*7.3+v.xy*.3; vec4 a=texture(uNz,p), b=texture(uNz,p*2.3+.3); float f=1.-R01(px,.006,.04); c*=mix(1.,mix(.52,1.36,R01(a.x*.6+b.y*.4,.38,.62)),.35+.65*f); return c*mix(.5,1.,smoothstep(.2,.9,z)); }
  if(k>77.5){ vec2 p=(vP.xy+vP.z*vec2(.73,.41)); float f=1.-R01(px,.008,.05), w=texture(uNz,p*1.9+r).y*.55+texture(uNz,p*5.3+.3).x*.45, s=texture(uNz,p*11.+.7).z; c=mix(c,L(vec3(128.,70.,28.)),R01(w,.47,.66)*mix(.45,.80,f)); c=mix(c,L(vec3(236.,196.,112.)),R01(1.-w,.56,.70)*.55*f); c=mix(c,L(vec3(92.,104.,44.)),step(.70,s)*.5*f); c*=N.z<.4?.80:1.; return c*(.90+.2*n2.x); }   // pancakes: gold, browned in patches, flecks of green
''')
a="k<76.5?.42:.26)"; assert t.count(a)==1; t=t.replace(a,"k<76.5?.42:k<77.5?.26:.34)"); open(p,'w').write(t)
p=R+'src/pages/place/tour3d/diorama/palette.ts'; t=open(p).read()
def s(a,b,n=1):
    global t; assert t.count(a)==n,(t.count(a),a); t=t.replace(a,b)
s("lanewood: 24, ","lanewood: 24, lanejeon: 24, "); s("lanewood: 77, ","lanewood: 77, lanejeon: 78, "); s("lanewood: [118, 90, 66], ","lanewood: [114, 95, 76], lanejeon: [212, 158, 72], "); s("laneshade: [66, 58, 50]","laneshade: [75, 66, 57]"); open(p,'w').write(t)
p=R+'scripts/diorama/parts.py'; t=open(p).read(); s("'lanewood','muteyellow'","'lanewood','lanejeon','muteyellow'"); open(p,'w').write(t)
p=R+'scripts/diorama/pack.py'; t=open(p).read(); s("'lanefoil','lanewood'}","'lanefoil','lanewood','lanejeon'}"); open(p,'w').write(t)
p=R+'scripts/diorama/gwangjang.py'; t=open(p).read()
s("ware(n[2:]) if n[:2]=='w_' and n!='w_packs' else kit(","ware(n[2:]) if n[:2]=='w_' and n!='w_packs' else inlane(ware(n[2:])) if n[:2]=='l_' else kit(")
s("class Shop:\n","""def inlane(m): # the same things in the paints of the lane
    S={I[a]:I[b] for a,b in dict(friedgold='lanejeon',friedbrown='lanejeon',stallsteel='lanepot').items()}; m.mat=[S.get(x,x) for x in m.mat]; return m
class Shop:
""")
s("K.put('w_'+goods[","K.put('l_'+goods[")
s("k=I['stallsteel']; m.mat=[I['lanepot'] if x==k else x for x in m.mat]; return m","return inlane(m)")
s("'friedgold' if i%3 else 'friedbrown',11) for i in range(6)]; tongs","'lanejeon',11) for i in range(6)]; tongs")
s("for z in(.92,1.24,1.56,1.88,2.20):","for z in(.90,1.18,1.46,1.74,2.02,2.30):")
s("""    for x in(-L/2+.05,L/2-.05):
        for y in(-1.18,1.18): rod(m,(x,y,0),(x,y,2.42),.022,'lanepot',5 if fine else 3)
        rod(m,(x,-1.48,2.42),(x,1.48,2.42),.018,'lanepot',4 if fine else 3)
""","""    for y in(-1.18,1.18): rod(m,(0,y,0),(0,y,2.42),.024,'lanepot',8 if fine else 3)
    for x in((-L/2,0,L/2) if fine else (0,)): rod(m,(x,-1.48,2.42),(x,1.48,2.42),.018,'lanepot',5 if fine else 3)
""")
open(p,'w').write(t)
