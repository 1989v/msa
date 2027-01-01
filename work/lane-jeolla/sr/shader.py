p='../../src/pages/place/tour3d/diorama/surface.glsl.ts'; s=open(p).read()
f='''float seam(vec2 q,float lam,float wob,float wid,float o,float px){ // dark joints about lam metres apart that run up a wall, each with its own strength and broken along its length
  float u=(q.x+(texture(uNz,q*vec2(.0061,.0031)+o).y-.5)*wob+(texture(uNz,q*vec2(.027,.013)+o*1.9).z-.5)*wob*.25)/lam, i=floor(u), d=abs(u-i-.5-.56*(h1(vec2(i,o*31.))-.5))*lam;
  return (1.-smoothstep(wid*.25,wid*.5+max(px*.8,wid*.4),d))*min(1.,wid*1.8/max(px,1e-3))*(.35+.65*h1(vec2(i+9.,o*17.)))*R01(texture(uNz,vec2(i*.371+o,q.y*.0029)).w,.34,.54); }
vec4 scarpFace(vec2 q,float o,float px){ // one side of a granite wall laid out in metres: x tone, y joints, z water marks, w rust
  vec4 m=texture(uNz,q*vec2(.0083,.0041)+o), s=texture(uNz,q*vec2(.061,.037)+o*1.7); vec2 u=vec2(q.x+.20*q.y+(m.x-.5)*16.,q.y);
  float j=max(max(seam(u,41.,22.,2.6,o+.11,px),seam(u,14.,9.,1.1,o+.47,px)*.80*R01(s.y*.4+m.y*.6,.36,.58)),max(seam(u,5.2,4.,.45,o+.83,px)*.55*R01(m.z,.40,.60),seam(vec2(q.y-q.x*.42,q.x),47.,26.,1.3,o+.29,px)*.60));
  return vec4(mix(.78,1.16,R01(m.w*.5+s.x*.5,.34,.66))*mix(.90,1.08,R01(texture(uNz,vec2(u.x*.041,q.y*.0042)+o*3.1).x,.32,.68)),j,texture(uNz,vec2(u.x*.019,q.y*.0019)+o).z*.58+texture(uNz,vec2(u.x*.071,q.y*.0050)+o).w*.42,m.z*.55+s.z*.45); }
vec3 scarp(vec3 c,vec3 N,vec4 n2,float veg,float tone){ // granite walls on a far ridge: pale and bare (tone 0), or darker, rusty and grown over (tone 1), with upright joints, black water marks and bushes on the ledges
  float w=smoothstep(.35,.65,N.x*N.x/max(1e-4,N.x*N.x+N.y*N.y)), fl=smoothstep(.50,.85,N.z), px=max(max(fwidth(vP.x),fwidth(vP.y)),fwidth(vP.z)); vec4 A=w>.99?vec4(0.):scarpFace(vP.xz,0.,px), B=w<.01?vec4(0.):scarpFace(vP.yz,.43,px), F=mix(A,B,w), a=texture(uNz,vP.xy*.0057+vP.z*.0043), b=texture(uNz,vP.xy*.031+vP.z*.027+.3), e=texture(uNz,vP.xy*.11+vP.z*.09);
  c=mix(mix(c,c*vec3(1.08,1.,.88),R01(a.x,.38,.62)),mix(L(vec3(146.,137.,126.)),L(vec3(178.,152.,128.)),R01(a.x*.6+b.y*.4,.40,.62)),tone); c=mix(c,L(vec3(158.,112.,78.)),R01(F.w,.56,.74)*mix(.16,.42,tone)); c=mix(c,L(vec3(226.,218.,202.)),R01(b.w*.6+e.x*.4,.55,.72)*mix(.35,.22,tone));
  c=mix(c,L(vec3(74.,72.,70.)),R01(F.z,.50,.68)*mix(.42,.58,tone)*(1.-fl)); c*=F.x*(1.-.72*F.y*(1.-.5*fl))*(.84+.32*e.z);
  float g=R01(veg+(a.z-.5)*.55*tone+(b.z-.5)*.75+(e.y-.5)*.45+F.y*.22*tone,.50,.68); if(g>0.){ float t=R01(b.x*.5+e.w*.5,.34,.66), pn=R01(a.w*.5+b.y*.5,.47,.56);
    vec3 su=mix(L(vec3(44.,60.,34.)),L(vec3(84.,98.,52.)),t), sp=mix(L(vec3(84.,100.,52.)),L(vec3(128.,136.,80.)),t), au=dFall(mix(L(vec3(104.,84.,50.)),L(vec3(128.,74.,46.)),R01(e.x,.44,.60))), wi=mix(L(vec3(100.,86.,74.)),L(vec3(128.,110.,95.)),t), v=uSeason<.5?sp:uSeason<1.5?su:uSeason<2.5?au:wi; v=mix(v,L(vec3(42.,56.,38.)),pn*.85)*.62*mix(1.,.45+1.1*e.z,1.-R01(px,2.,9.)); c=mix(c,v,g); }
  gH=((1.-g)*(-F.y*1.4+b.x*.9)+g*e.z*1.6)*(1.-R01(px,.8,5.)); gHs=.8; gRough=1.; return c; }
'''
a='vec4 torFace(vec2 q,float o,float px){'; assert s.count(a)==1; s=s.replace(a,f+a)
b='if(kd==27) return vB.y>17.5?'; assert s.count(b)==1; s=s.replace(b,'if(kd==27) return vB.y>20.5?scarp(c,N,n2,vQ.x,vQ.y):vB.y>17.5?'); open(p,'w').write(s)
p='../../src/pages/place/tour3d/diorama/palette.ts'; s=open(p).read(); import re
for pat,new in((r'  moor: 42, moorbed: 42,','  scarp: 27, moor: 42, moorbed: 42,'),(r'  moor: \[178, 146, 98\],','  scarp: [212, 198, 172], moor: [178, 146, 98],')): assert s.count(pat.replace('\\',''))==1,pat; s=s.replace(pat.replace('\\',''),new)
i=s.index('bambooculm: 23, bamboopole: 24, bambooleaf: 9,'); s=s[:i]+'scarp: 21, '+s[i:]; open(p,'w').write(s)
