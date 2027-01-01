import re
D='../../src/pages/place/tour3d/diorama/'
M=dict(arcfloor=(24,42,(116,111,104)),arcroad=(24,42.3,(88,87,85)),arcwall=(24,43,(222,212,192)),arcwhite=(24,43,(226,226,220)),arcsteel=(24,43,(108,110,112)),awnnavy=(24,44,(22,44,148)),arcsail=(24,45,(236,236,230)),nightsail=(24,45.4,(236,236,230)),autopaint=(24,46,(200,200,200)))
p=open('parts.py').read(); assert 'arcfloor' not in p
p=p.replace("MATS+=['weldtuff']\n","MATS+=['weldtuff']\nMATS+=["+','.join(repr(k) for k in M)+"]   # a covered market by day: floor, road, walls, posts and steel in the light of white sails, the sails themselves, navy cloth; car paint, its colour taken from the shade of the piece\n",1); open('parts.py','w').write(p)
t=open(D+'palette.ts').read(); L=t.split('\n'); at=[i for i,l in enumerate(L) if re.match(r'\s*weldtuff',l)]; assert len(at)==3,at
f=[lambda v:str(v[0]),lambda v:str(v[1]),lambda v:'[%d, %d, %d]'%v[2]]
for j in(2,1,0): L.insert(at[j]+1,'  '+', '.join(f'{k}: {f[j](v)}' for k,v in M.items())+',')
open(D+'palette.ts','w').write('\n'.join(L))
g=open(D+'surface.glsl.ts').read()
a="  if(kd==21) return facade(c,r,n1,st);\n"; assert g.count(a)==1
g=g.replace(a,"  if(kd==24&&vB.y>41.5) return arcade(c,N,vQ,n0,n1,n2,st,r);\n"+a)
b="vec3 sailCloth("; assert g.count(b)==1
fn='''vec3 arcade(vec3 c,vec3 N,vec2 q,vec4 n0,vec4 n1,vec4 n2,vec4 st,float r){ // what stands beneath the white sails of a covered market, the sails, and the paint of cars
  if(vB.y>45.5){ int i=int(r*8.); c=L(i==0?vec3(228.,229.,226.):i==1?vec3(150.,154.,158.):i==2?vec3(66.,69.,74.):i==3?vec3(30.,31.,35.):i==4?vec3(38.,52.,84.):i==5?vec3(138.,30.,32.):i==6?vec3(38.,72.,132.):vec3(196.,188.,172.)); gRough=.30; gMirror=.14; gCoat=.05; return c*.92; }
  if(vB.y>44.5){ gRough=.5; float k=texture(uNz,vP.xy*.21).x; return c*mix(.90,1.03,R01(k*.6+n1.x*.4,.34,.62)); }
  if(vB.y>43.5){ gRough=.62; gH=n2.x*.006; gHs=1.; return c*(.90+.20*n1.x); }
  if(vB.y>42.5){ c*=mix(.92,1.06,r)*(.94+.10*n2.x); c=mix(c,c*vec3(.74,.70,.64),R01(st.y,.52,.86)*.42*(1.-R01(abs(N.z),.3,.8))); gRough=.8; return c; }
  float px=max(fwidth(vP.x),fwidth(vP.y)), fn=1.-R01(px,.02,.16); vec4 a=texture(uNz,vP.xy*.031+.2), b=texture(uNz,vP.xy*.17+.6); bool road=vB.y>42.2;   // floor of worn tar: patches of other years, dark seams, pale wear, spots of grease and gum
  c*=mix(.86,1.12,R01(a.x*.6+b.y*.4,.36,.64)); vec2 w=vP.xy/vec2(5.2,3.4)+(a.zw-.5)*.5, i=floor(w), f=abs(fract(w)-.5); float pt=h1(i+3.), seam=max(smoothstep(.492-px*.15,.497,f.x),smoothstep(.489-px*.2,.496,f.y)); c*=mix(1.,pt>.72?.80:pt<.2?1.13:1.,road?.5:.9); c=mix(c,c*.52,seam*step(.35,h1(i+9.))*(1.-R01(px,.03,.25))*.8);
  c=mix(c,c*.66,R01(b.w*.55+n2.y*.45,.56,.68)*.55); c=mix(c,L(vec3(168.,163.,154.)),R01(b.z*.5+n1.y*.5,.56,.74)*.22); c*=mix(1.,.90+.20*n2.z,fn); gH=n2.z*.003; gHs=1.; gRough=mix(.78,.50,R01(a.w*.5+b.x*.5,.48,.64)); return c; }
'''
g=g.replace(b,fn+b)
for o,n in((" if(kq==24&&vB.y>34.5) reflectedLight"," if(kq==24&&vB.y>34.5&&vB.y<36.5) reflectedLight"),(" if(kq==24&&vB.y>35.5){ float b=dot"," if(kq==24&&vB.y>35.5&&vB.y<36.5){ float b=dot")): assert g.count(o)==1,o; g=g.replace(o,n)
o="   // daylight through a milky roof\n"; assert g.count(o)==1
g=g.replace(o,o+''' if(kq==24&&vB.y>41.5&&vB.y<45.5){ // under white sails the whole roof gives light, and at night a violet line runs along the gutter below them
  float k=vB.y<42.5?1.25:vB.y<43.5?.55:vB.y<44.5?.45:gN.z<0.?1.75:0.; reflectedLight.indirectDiffuse+=uSky*diffuseColor.rgb*k; vec3 n=vB.y<42.5?vec3(.30,.25,.13):vB.y<43.5?vec3(.13,.09,.08):vec3(.05); if(vB.y>45.2&&gN.z<0.) n=mix(vec3(.66,.26,.92),vec3(.22,.16,.44),smoothstep(.2,4.6,vQ.y)); reflectedLight.indirectDiffuse+=uNight*diffuseColor.rgb*n; }
''')
open(D+'surface.glsl.ts','w').write(g)
