import os,re
V=os.path.expanduser('~/IdeaProjects/msa-diorama-jeju/portal-fe/src/pages/place/tour3d/diorama/')
def sub(f,*prs):
    s=open(V+f).read()
    for a,b in prs: assert s.count(a)==1,(f,s.count(a),a[:80]); s=s.replace(a,b)
    open(V+f,'w').write(s)
sub('surface.glsl.ts',
 ('uShot,uMeadow,uMown; uniform mat4 uMirM;','uShot,uMeadow,uMown,uDeep; uniform vec4 uShoal[4]; uniform mat4 uMirM;'),
 ('vec3 turfed(vec3 c,vec3 N,vec4 n1,vec4 n2,float e){','''vec3 ashbed(vec3 c,vec3 N,vec4 n1,vec4 n2,float rust,float gloom){ // dark ash of a cone by the sea: thin beds that all lean away from the crater and hardly any upright joints. rust: weathered orange beds, gloom: how far in under a roof
  float px=max(max(fwidth(vP.x),fwidth(vP.y)),fwidth(vP.z)); vec4 g=texture(uNz,vP.xy*.0047+vP.z*.003), m=texture(uNz,vP.xy*.031+vP.z*.027+.7), s=texture(uNz,vP.xy*.17+vP.z*.13), d=texture(uNz,vP.xy*.013+vP.z*.011+.2);
  float z=vP.z+.09*vP.x-.285*vP.y+(g.x-.5)*7.+(m.y-.5)*1.2+(s.x-.5)*.14, pz=max(fwidth(z),1e-4), a=floor(z/2.1), b=floor(z/.58), e=floor(z/.17), ha=h1(vec2(a,3.)), hb=h1(vec2(b,9.)), f1=1.-R01(pz,.7,2.6), f2=1.-R01(pz,.20,.75), f3=1.-R01(pz,.05,.19);
  float tone=mix(1.,mix(.66,1.30,ha),f1)*mix(1.,mix(.70,1.24,hb),f2)*mix(1.,mix(.84,1.13,h1(vec2(e,5.))),f3)*mix(.78,1.20,R01(m.w*.55+s.x*.45,.30,.70));
  float be=max(.55*f1*groove(fract(z/2.1),max(.09,1.5*pz/2.1)),.48*f2*groove(fract(z/.58),max(.16,1.5*pz/.58))*step(.25,hb)*R01(s.z,.22,.48)); be=max(be,.30*f3*groove(fract(z/.17),max(.24,1.5*pz/.17)));
  float cr=(1.-smoothstep(.0,.006+.02*R01(px,.1,1.6),abs(texture(uNz,vec2((vP.x+vP.y)*.017,vP.z*.005)+ha*.13).y-.5)))*R01(m.y,.52,.68)*(1.-R01(px,.4,1.4));
  c*=mix(vec3(.94,.97,1.02),vec3(1.06,1.,.92),R01(m.x*.5+hb*.5,.35,.65))*tone*(1.-be)*(1.-.4*cr); c=mix(c,L(vec3(138.,130.,118.)),R01(d.y*.6+s.w*.4,.56,.74)*.16*(1.-gloom)); c=mix(c,L(vec3(168.,100.,54.))*tone,R01(rust+(s.z-.5)*.5+(hb-.5)*.7,.42,.80)*.72);
  if(uDeep>-1e8){ float up=vP.z-uDeep+(m.x-.5)*3.4; c*=mix(.40,1.,smoothstep(.8,4.6,up)); c*=mix(vec3(1.12,.95,.80),vec3(1.),smoothstep(2.5,13.,up)); }
  c*=(.78+.44*n2.z)*mix(1.,.14,gloom); gH=-be*.13*(1.-R01(px,.25,1.2))+s.x*.20*(1.-R01(px,.4,2.))+n1.y*.06+n2.z*.02; gHs=1.; gRough=.95; return c; }
vec3 turfed(vec3 c,vec3 N,vec4 n1,vec4 n2,float e,float gloom){'''),
 ("h=0.; c=crag(c,N,n1,n2,0.,1.); if(on<=0.) return c;","h=0.; c=ashbed(c,N,n1,n2,0.,gloom); if(on<=0.) return c;"),
 ('if(kd==27) return vB.y>15.5?turfed(c,N,n1,n2,vQ.x):','if(kd==27) return vB.y>16.5?ashbed(c,N,n1,n2,clamp(vQ.x,0.,1.),clamp(vQ.y,0.,1.)):vB.y>15.5?turfed(c,N,n1,n2,vQ.x,clamp(vQ.y,0.,1.)):'),
 ('vec3 ground(vec3 N,vec4 n0,vec4 n1,vec4 n2){','''vec3 openWater(){ // the sea from above. Where the site says how deep it is: dark blue, with green patches over a shallow bed
  vec3 c=mix(L(vec3(47.,55.,44.)),L(vec3(34.,60.,62.)),uSea); if(uDeep<-1e8) return c; vec4 a=texture(uNz,vP.xy*.0071+.3), b=texture(uNz,vP.xy*.031+.1), d=texture(uNz,vP.xy*.0017); c=L(vec3(10.,30.,46.))*mix(.80,1.22,R01(d.x*.6+a.y*.4,.35,.65)); float t=0.;
  for(int i=0;i<4;i++) if(uShoal[i].z>0.) t=max(t,uShoal[i].w*(1.-smoothstep(.30,1.,length(vP.xy-uShoal[i].xy)/uShoal[i].z))); t*=R01(a.x*.50+b.y*.50+(t-.5)*.16,.40,.58); return mix(c,mix(L(vec3(20.,84.,82.)),L(vec3(48.,118.,102.)),R01(b.z,.45,.7)),t); }
vec3 ground(vec3 N,vec4 n0,vec4 n1,vec4 n2){'''),
 ('gWet=wa; if(wa>0.){ c=mix(c,mix(L(vec3(47.,55.,44.)),L(vec3(34.,60.,62.)),uSea),wa);','gWet=wa; if(wa>0.){ c=mix(c,openWater(),wa);'),
 ('if(wa>0.){ c=mix(c,mix(L(vec3(47.,55.,44.)),L(vec3(34.,60.,62.)),uSea),wa); gMirror=wa*.62; gH=mix(gH,','if(wa>0.){ c=mix(c,openWater(),wa); gMirror=wa*.62; gH=mix(gH,'),
 ('F=.04+.96*pow(1.-min(1.,max(dot(V,gN),0.)+.06*sea),5.);','F=(.04+.96*pow(1.-min(1.,max(dot(V,gN),0.)+.06*sea),5.))*(sea>0.&&uDeep>-1e8?.55:1.);'))
sub('palette.ts',('tuffbed: 12','tuffbed: 17'),('tuffbed: [92, 92, 91]','tuffbed: [76, 70, 64]'),('turftuff: [100, 98, 94]','turftuff: [76, 70, 64]'))
sub('material.ts',('uMown: { value: 0 }, uSea: { value: 0 },','uMown: { value: 0 }, uSea: { value: 0 }, uDeep: { value: -1e9 }, uShoal: { value: Array.from({ length: 4 }, () => new THREE.Vector4()) },'))
sub('scene.ts',('  surface.uniforms.uMown.value = header.mown ? 1 : 0;\n','  surface.uniforms.uMown.value = header.mown ? 1 : 0;\n  surface.uniforms.uDeep.value = header.deep ? header.deep.z : -1e9;\n  header.deep?.shoals.forEach((shoal, i) => (surface.uniforms.uShoal.value as THREE.Vector4[])[i]?.set(...shoal));\n'))
sub('container.ts',("  /** The open ground between the houses is concrete",'  /** Dark blue sea: height of its surface, and up to four shallow places as x, y, radius and how clearly the bed shows through, 0-1. */\n  deep?: { z: number; shoals: [number, number, number, number][] };\n  /** The open ground between the houses is concrete'))
