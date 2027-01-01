import os
D=os.environ['LANE_ROOT']+'/portal-fe/src/pages/place/tour3d/diorama/'
p=D+'palette.ts'; l=open(p).read().split('\n')
def after(key,line):
    k=[i for i,x in enumerate(l) if x.startswith('  laneshade: '+key)]; assert len(k)==1,key; l.insert(k[0]+1,line)
names='gateasphalt tarpatch stainwhite stainpanel sootframe oldawning tanawning sootbrick paintbrick rustblind oldshutter dullvinyl letterdark mouthshade'.split()
kind=dict(sootbrick=17,paintbrick=17); var=dict(gateasphalt=79,tarpatch=50,stainwhite=79.1,stainpanel=79.2,sootframe=79.2,oldawning=79.2,tanawning=79.2,sootbrick=1,paintbrick=1,rustblind=6,oldshutter=6,dullvinyl=79.3,letterdark=6,mouthshade=79.4)
col=dict(gateasphalt=(52,53,56),tarpatch=(37,38,41),stainwhite=(222,223,219),stainpanel=(172,162,142),sootframe=(172,167,156),oldawning=(108,113,106),tanawning=(128,112,88),sootbrick=(86,60,50),paintbrick=(106,42,31),rustblind=(112,58,42),oldshutter=(98,94,88),dullvinyl=(206,202,186),letterdark=(92,95,100),mouthshade=(15,13,11))
after('24',' '+''.join(f' {n}: {kind.get(n,24)},' for n in names)); after('70',' '+''.join(f' {n}: {var[n]},' for n in names)); after('[',' '+''.join(f' {n}: [{col[n][0]}, {col[n][1]}, {col[n][2]}],' for n in names))
open(p,'w').write('\n'.join(l))
p=D+'surface.glsl.ts'; t=open(p).read()
F='''float crackEdge(vec2 p){ vec2 i=floor(p), f=fract(p), m=vec2(0.); float b=9.; for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ vec2 g=vec2(float(x),float(y)), o=g+.5+(vec2(h1(i+g),h1(i+g+31.7))-.5)*.86-f; float d=dot(o,o); if(d<b){ b=d; m=o; } } b=9.; for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ vec2 g=vec2(float(x),float(y)), o=g+.5+(vec2(h1(i+g),h1(i+g+31.7))-.5)*.86-f, e=o-m; if(dot(e,e)>1e-4) b=min(b,dot(.5*(m+o),normalize(e))); } return b; }   // distance to the line between two cells
vec3 marketMouth(vec3 c,vec3 N,vec2 q,vec4 n0,vec4 n1,vec4 n2,float r){ // the road, the weathered paint and the dark at the mouth of an old market street
  float k=vB.y;
  if(k>79.35){ vec3 v=normalize(cameraPosition-vec3(vP.x,vP.z,-vP.y)); if(dot(vec3(v.x,-v.z,v.y),N)<0.) discard; if(fallDot(9.)>mix(.80,.56,R01(vP.z,3.8,7.8))*(1.-.85*uNight)) discard; gRough=1.; return c; }   // what an eye in the sun sees under the roof: less than is there. From inside nothing of it is seen
  if(k>79.25){ vec3 v=normalize(cameraPosition-vec3(vP.x,vP.z,-vP.y)); float g=1.-abs(dot(vec3(v.x,-v.z,v.y),N)), f=texture(uNz,vec2(q.x*.9+vP.x*.4,vP.z*.35)).x*.6+texture(uNz,vec2(q.x*2.9,vP.z*.8+r)).y*.4; if(fallDot(7.)>.30+.34*R01(f,.42,.64)+.45*g*g) discard; gRough=.22; gMirror=.10; return c*mix(.62,1.12,R01(f,.36,.66)); }   // clear plastic gone dull along its folds
  if(k>79.05){ vec2 t=normalize(vec2(-N.y,N.x)+vec2(1e-4,0.)); float h=dot(vP.xy,t), z=vP.z, up=abs(N.z), px=max(fwidth(h),fwidth(z)), near=1.-R01(px,.02,.16), s=texture(uNz,vec2(h*.83+r*3.1,z*.035)).x*.55+mix(.5,texture(uNz,vec2(h*3.7,z*.075+.4)).z,near)*.45, b=texture(uNz,vec2(h*.21+r,z*.19)).y, w=k<79.15?1.:0.;
    float run=R01(s,.49,.66)*R01(b,.34,.60)*(1.-R01(up,.3,.8)); c*=mix(.93,1.05,n1.x)*(1.-mix(.44,.30,w)*run); c=mix(c,c*vec3(.80,.74,.64),R01(b*.6+n0.y*.4,.50,.70)*mix(.55,.35,w)); if(up>.5) c*=.80+.20*n1.y;
    if(w>.5){ float j=abs(fract(q.x/2.9+.36)-.5)*2.9, u=R01(texture(uNz,vec2(h*1.9,z*.13)).w*.55+n1.z*.45,.46,.62); c*=1.-.55*(1.-smoothstep(.006,.014+px,j)); c=mix(c,L(vec3(128.,74.,44.)),clamp(u*(1.-smoothstep(.0,.20,j))*.62+R01(s*.5+texture(uNz,vec2(h*.37,z*.29)).z*.5,.585,.66)*.50,0.,.7)*(1.-.6*R01(up,.3,.8))); }   // joints of the beam, rust running from them
    gRough=.72; return c; }
  float px=max(fwidth(vP.x),fwidth(vP.y)); vec2 p=vP.xy; vec4 a=texture(uNz,p*.019+.2), b=texture(uNz,p*.11+.6), d=texture(uNz,p*.43+.1); c*=mix(.86,1.16,R01(a.x*.6+b.y*.4,.34,.66)); c=mix(c,c*.74,R01(a.w*.6+b.z*.4,.56,.64)*.55); c*=mix(1.,.72+.56*n2.z,1.-R01(px,.03,.3));   // the same tar as the city roads, older
  c=mix(c,L(vec3(112.,108.,101.)),R01(b.x*.5+d.y*.5,.50,.68)*.34); c=mix(c,c*.58,R01(d.z*.6+a.w*.4,.55,.67)*.55);
  float w=max(.010,px*.8), on=R01(a.y*.45+b.w*.55,.44,.54), e=crackEdge(p/2.9+(b.xy-.5)*1.3+(d.xy-.5)*.34)*2.9, thin=min(1.,.022/w); c*=1.-.66*on*thin*(1.-smoothstep(w*.5,w*1.5,e+.010*(d.w-.5)));
  float y=R01(b.z*.55+d.w*.45,.545,.63); if(y>0.&&px<.12){ float e2=crackEdge(p/.36+(d.zw-.5)*.9)*.36; c*=1.-.60*y*(1.-R01(px,.03,.12))*(1.-smoothstep(.004,.010+px*.8,e2)); c*=1.-.12*y; }   // where it has broken into small scales
  gH=n2.z*.004; gHs=1.-R01(px,.02,.2); gRough=.86; return c; }
'''
a='vec3 arcade(vec3 c,vec3 N,vec2 q,vec4 n0'; assert t.count(a)==1; t=t.replace(a,F+a)
a='  if(kd==24&&vB.y>69.5&&vB.y<79.5) return stallStuff(c,N,vQ,n0,n1,n2,r);'; assert t.count(a)==1; t=t.replace(a,'  if(kd==24&&vB.y>78.5&&vB.y<79.5) return marketMouth(c,N,vQ,n0,n1,n2,r);\n'+a.replace('<79.5','<78.5'))
a='if(kq==24&&vB.y>69.5&&vB.y<79.5){'; assert t.count(a)==1; t=t.replace(a,a.replace('<79.5','<78.5'))
open(p,'w').write(t)
