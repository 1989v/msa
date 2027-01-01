D='portal-fe/src/pages/place/tour3d/diorama/'
p=D+'material.ts'; s=open(p).read(); a=".replace('#include <map_fragment>', 'gN=normalize(vNw)*"; assert s.count(a)==1
open(p,'w').write(s.replace(a,".replace('#include <map_fragment>', 'if(vP.z<uCut) discard; gN=normalize(vNw)*"))
p=D+'surface.glsl.ts'; s=open(p).read(); a="  if(kd==23) return ground(N,n0,n1,n2);\n"; assert s.count(a)==1
s=s.replace(a,"  if(kd==23&&uCut>-1e6&&!gl_FrontFacing) return underside(n0,n1);\n"+a); b="vec3 ground(vec3 N,vec4 n0,vec4 n1,vec4 n2){"; assert s.count(b)==1
s=s.replace(b,"""// the land from below, as a mirror image shows it at the foot of a bank: one plain colour, and nothing where the land is under water
vec3 underside(vec4 n0,vec4 n1){ vec3 d=(texture(uGa,vec2(vP.x+uR,uR-vP.y)/(2.*uR)).rgb*255.-128.)/127.*6.; if(d.b>0.) discard; gRough=.95; return mix(L(vec3(132.,124.,108.)),L(vec3(96.,112.,58.)),step(0.,d.g))*(.85+.3*n1.x); }
"""+b); open(p,'w').write(s)
