/** GLSL of the shared diorama surface. World axes inside the shader: x east, y north, z up, metres. */
const GRADE = /* glsl */ `
vec3 dGrade(vec3 a){
  a=max(a,0.)*uEV; float m=max(a.b-max(a.r,a.g),0.); a.g+=.20*m; a.r-=.02*m; a=max(a,0.)*vec3(1.015,1.,.985);
  float L=dot(a,vec3(.2126,.7152,.0722)), t=L*(1.+L/25.)/(1.+L); a=mix(a*(1.+a/25.)/(1.+a),a*(t/max(L,1e-5)),.55);
  a=max(a*1.42,0.); vec3 y=mix(1.055*pow(max(a,1e-7),vec3(1./2.4))-.055,a*12.92,step(a,vec3(.0031308))); y=clamp(y,0.,1.2);
  const float p=.47; y=mix(1.-(1.-p)*pow(max(1.-y,0.)/(1.-p),vec3(1.48)),p*pow(max(y,0.)/p,vec3(1.92)),step(y,vec3(p)));
  float l=dot(y,vec3(.299,.587,.114)); return clamp(l+(y-l)*1.16,0.,1.); }
vec3 dSky(vec3 n){ float v=asin(clamp(n.z,0.,1.))/1.5708; float u=atan(n.x,n.y)/6.28318+.62; vec3 c=pow(textureGrad(uSkyMap,vec2(u,1.-v),vec2(.0004,0.),vec2(0.,.001)).rgb,vec3(2.2))*3.2; c*=uSky/vec3(.175,.215,.335); float dark=smoothstep(.10,.03,uSky.r); c=mix(c,mix(vec3(.0085,.0085,.0125),vec3(.0010,.0021,.0062),smoothstep(0.,.36,v))+c*.018,dark); return mix(c,uHaze,exp(-v*22.)*.55*(1.-dark)); }`;
const TINT = /* glsl */ `vec3 L(vec3 c){ return pow(c/255.,vec3(2.2)); }`;
const SEASON = /* glsl */ `vec3 dSeason(float r,vec3 c){ // leaf colour through the year: spring, summer, autumn, winter
  vec3 sp=mix(L(vec3(142.,164.,82.)),L(vec3(236.,196.,206.)),step(.80,r)), au=mix(L(vec3(196.,120.,40.)),L(vec3(170.,56.,30.)),step(.55,r)); au=mix(au,L(vec3(206.,168.,52.)),step(.80,r)); vec3 wi=L(vec3(100.,87.,73.)); float l=dot(c,vec3(.333))/.055;
  return uSeason<.5?sp*l:uSeason<1.5?c:uSeason<2.5?au*l:wi*l; }
`;
const vertexHead = /* glsl */ `
attribute vec4 aP; attribute vec4 aN; attribute vec2 aU; uniform sampler2D uTab;
varying vec3 vP; varying vec3 vNw; varying vec2 vQ; flat varying vec4 vA; flat varying vec4 vB; varying vec2 vL;
vec3 dOct(vec2 e){ e=(e*255.-128.)/127.; vec3 v=vec3(e,1.-abs(e.x)-abs(e.y)); if(v.z<0.) v.xy=(1.-abs(v.yx))*vec2(v.x>=0.?1.:-1.,v.y>=0.?1.:-1.); return normalize(v); }`;
const vertexBody = /* glsl */ `vec3 transformed=position;
 { vec4 dp=vec4(position,1.); vec3 dn=dOct(aN.xy); float ir=0.;
 #ifdef USE_INSTANCING
 dp=instanceMatrix*dp; mat3 iw=mat3(instanceMatrix); dn=iw*(dn/vec3(dot(iw[0],iw[0]),dot(iw[1],iw[1]),dot(iw[2],iw[2]))); ir=fract(sin(dot(instanceMatrix[3].xyz,vec3(12.99,78.23,37.7)))*4375.5);
 #endif
 vec3 wz=(modelMatrix*dp).xyz; vP=vec3(wz.x,-wz.z,wz.y); vec3 wn=normalize(mat3(modelMatrix)*dn); vNw=vec3(wn.x,-wn.z,wn.y);
 float mr=floor(aP.w*65535.+.5); float rn=floor(mr/256.); int mi=int(mr-rn*256.); vA=texelFetch(uTab,ivec2(mi*2,0),0); vB=texelFetch(uTab,ivec2(mi*2+1,0),0); vB.w=fract(rn/255.*.999+ir); vL=aN.zw; float k=vA.w;
 vQ=aU*(vB.x>=0.?vec2(1./512.):k==1.||k==2.||k==20.?vec2(1./128.,1./512.):k==13.?vec2(1./128.,1./64.):k==21.?vec2(1./64.):vec2(1./256.)); }`;
const fragmentHead = /* glsl */ `
precision highp sampler2DArray;
uniform float uEV,uR,uSeason,uNight,uRef,uSea; uniform sampler2DArray uTex,uPav; uniform sampler2D uNz,uGa,uGb,uGc,uSkyMap; uniform vec3 uSky,uGnd,uHaze;
varying vec3 vP; varying vec3 vNw; varying vec2 vQ; flat varying vec4 vA; flat varying vec4 vB; varying vec2 vL;
${GRADE}
#define R01(x,a,b) clamp(((x)-(a))/((b)-(a)),0.,1.)
float gH=0.,gHs=0.,gRough=.8,gSkyVis=1.,gMirror=0.,gGlow=0.,gRow=-9.,gRowH=0.; vec3 gMetal=vec3(0.),gRowT=vec3(0.),gFlat=vec3(0.);
#define PITCH .36
#define COVER .098
// light that reaches a point between the rows of round cover tiles from direction l
float dRows(vec3 l){ if(gRow<-1.) return 1.; float t=dot(l,gRowT), n=max(dot(l,gFlat),.02), s=t<0.?-1.:1., d=mod(-gRow*s,PITCH); if(d<COVER*.4) d+=PITCH; float k=1./length(vec2(t,n)), p=(d*n-(.045-gRowH)*abs(t))*k; return smoothstep(COVER*.78,COVER*1.12,p); }
${TINT}
float h1(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
vec3 dBump(vec3 N,float h){ vec3 dx=dFdx(vP),dy=dFdy(vP); vec3 r1=cross(dy,N),r2=cross(N,dx); float det=dot(dx,r1); vec3 g=sign(det)*(dFdx(h)*r1+dFdy(h)*r2); return normalize(abs(det)*N-g); }
${SEASON}vec3 weather(vec3 c,vec4 n0,vec4 n1,vec4 n2,vec4 st,float nz){ c=mix(c,L(vec3(134.,126.,116.)),R01(n0.x,.35,.78)*.45); c=mix(c,L(vec3(84.,78.,72.)),R01(st.y,.52,.80)*.62*(1.-R01(nz,.3,.7))); c=mix(c,L(vec3(104.,101.,92.)),R01(n1.x,.54,.80)*mix(.12,.6,R01(nz,.2,.9))); c=mix(c,L(vec3(76.,72.,65.)),R01(n2.y,.60,.82)*.5); return mix(c,L(vec3(214.,208.,196.)),R01(n2.x,.64,.86)*.4)*(.72+.56*n2.z); }
vec3 facade(vec3 c,float r,vec4 n1,vec4 st){
  int k=int(vB.y+.5); float u=vQ.x,v=vQ.y; float r2=fract(r*7.13),r3=fract(r*13.7); vec3 wall=c; float fh=k==0?2.9:k==2?3.9:3.3, bw=k==0?mix(3.4,4.4,r2):k==1?mix(1.5,3.2,r2):k==2?mix(1.2,1.8,r2):k==3?mix(2.2,3.6,r2):2.6;
  if(k==0) wall=mix(L(vec3(222.,216.,204.)),L(vec3(190.,184.,176.)),r2); else if(k==1) wall=mix(L(vec3(176.,172.,164.)),L(vec3(128.,126.,124.)),r2); else if(k==3) wall=r2<.4?L(vec3(198.,190.,178.)):r2<.7?L(vec3(150.,142.,134.)):L(vec3(212.,206.,196.)); else if(k==4) wall=mix(L(vec3(122.,95.,82.)),L(vec3(98.,80.,72.)),r2); else if(k==6) wall=r2<.18?L(vec3(226.,196.,120.)):r2<.34?L(vec3(150.,196.,204.)):r2<.50?L(vec3(222.,164.,150.)):r2<.64?L(vec3(166.,198.,160.)):r2<.80?L(vec3(232.,226.,212.)):L(vec3(128.,160.,196.)); else if(k==5) wall=r2<.4?L(vec3(124.,98.,86.)):L(vec3(196.,187.,172.)); else wall=mix(L(vec3(120.,136.,142.)),L(vec3(150.,150.,148.)),r2);
  vec2 g=vec2(u/bw,v/fh), f=fract(g), id=floor(g); vec2 aa=fwidth(g); float wx=k==0?.40:k==1?.44:k==2?.47:k==3?.36:.27, y0=k==0?.18:k==1?.28:k==2?.05:.30, y1=k==0?.86:k==1?.86:k==2?.97:.80; if(r3>.5&&k==1) wx=.5;
  float wn=smoothstep(wx+aa.x,wx-aa.x,abs(f.x-.5))*smoothstep(y0-aa.y,y0+aa.y,f.y)*smoothstep(y1+aa.y,y1-aa.y,f.y); float far=R01(max(aa.x,aa.y),.35,.9); wn=mix(wn,wx*2.*(y1-y0),far); if(v<.35) wn=0.;
  bool gf=v<fh&&(k==3||k==4||k==1); if(gf){ wn=smoothstep(.485+aa.x,.485-aa.x,abs(f.x-.5))*smoothstep(.06,.09,f.y)*smoothstep(.74,.71,f.y); if(f.y>.76&&k!=1) { float sg=h1(vec2(floor(u/7.),r)); wall=mix(wall,sg<.3?L(vec3(70.,84.,104.)):sg<.5?L(vec3(132.,74.,66.)):sg<.7?L(vec3(86.,104.,84.)):L(vec3(206.,202.,192.)),.55); }; }
  float rv=h1(id+r*91.); vec3 glass=mix(L(vec3(34.,42.,48.)),L(vec3(98.,108.,110.)),rv*.7); float fr=smoothstep(.04+aa.x,.04,abs(fract(f.x*2.)-.5))*(1.-far); glass=mix(glass,L(vec3(196.,196.,192.)),fr*.6*step(float(k),1.5)); float rec=smoothstep(y1-.10,y1,f.y)*(1.-far); glass*=1.-.55*rec;
  float bk=1.; if(k==4||k==5&&r2<.5){ vec2 b=vec2(u/.21,v/.07); b.x+=.5*mod(floor(b.y),2.); vec2 e=fract(b); float ba=1.-R01(max(fwidth(b.x),fwidth(b.y)),.3,1.); bk=mix(1.,mix(.74,1.06,h1(floor(b)))*mix(.72,1.,step(.10,e.x)*step(.14,e.y)),ba); }
  wall*=bk*mix(.86,1.08,n1.x); wall=mix(wall,L(vec3(96.,92.,86.)),R01(st.y,.5,.85)*.45); float sl=smoothstep(.035+aa.y,.035,f.y)*(1.-far); wall*=1.-.22*sl; gMirror=wn*.75; gRough=mix(.85,.12,wn); gH=-wn*.10; gHs=1.-far; gGlow=wn*uNight*mix(step(.68,rv)*(.3+.7*h1(id*1.7+r*37.)),.2,far); return mix(wall*.70,glass,wn); }
// crowns of a forest seen from afar: x height above the gap between them (0-1), y a number for each tree
vec2 crowns(vec2 p){ vec2 i=floor(p),f=fract(p); vec2 best=vec2(0.); for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ vec2 g=vec2(float(x),float(y)); float a=h1(i+g),b=h1(i+g+31.7); vec2 d=g+.5+(vec2(a,b)-.5)*.8-f; float h=(1.-dot(d,d)*mix(1.35,2.4,a))*mix(.72,1.,b); if(h>best.x) best=vec2(h,fract(a*7.3+b)); } return best; }
vec3 cliff(vec3 c,vec3 N,vec4 n1,vec4 n2){ // bedrock: vertical joints, tilted beds, moss on ledges, dark damp streaks
  vec2 h=normalize(N.xy+1e-4), u=vec2(dot(vP.xy,vec2(-h.y,h.x)),vP.z); vec4 a=texture(uNz,u*vec2(.095,.012)+.13), b=texture(uNz,vec2(u.x*.017,u.y*.11+u.x*.012)), d=texture(uNz,vP.xy*.021+vP.z*.017); float jt=smoothstep(.30,.46,a.y), bd=smoothstep(.34,.48,b.y); float f=1.-R01(max(fwidth(u.x),fwidth(u.y)),.5,4.);
  c=mix(c*.74,c*1.16,R01(d.x,.3,.7)); c=mix(c,L(vec3(146.,136.,118.)),R01(d.y,.55,.8)*.5); c*=mix(1.,mix(.46,1.,jt)*mix(.66,1.,bd),f*.85+.15)*(.72+.56*n2.z); c=mix(c,L(vec3(58.,56.,52.)),R01(texture(uNz,u*vec2(.045,.006)).x,.56,.78)*.5); c=mix(c,L(vec3(70.,82.,44.)),smoothstep(.35,.75,N.z)*R01(d.z,.35,.6)*(vB.y>.5?.22:.85));
  gH=(jt*.30+bd*.18)*f+n1.y*.12+n2.z*.02; gHs=1.; gRough=.95; return c; }
vec3 sward(vec4 n0,vec4 n1,vec4 n2,float px){ vec3 gc=mix(L(vec3(66.,86.,40.)),L(vec3(94.,105.,56.)),R01(n0.y,.3,.7)); gc*=.62+.76*mix(n2.z,.5,R01(px,.03,.3)); gc=mix(gc,L(vec3(70.,84.,40.)),R01(n1.x,.55,.8)*.5); { vec4 bd=texture(uNz,vP.xy*2.7); float nb=1.-R01(px,.004,.03); gc*=mix(1.,.55+.9*bd.z,nb); gc=mix(gc,L(vec3(150.,142.,92.)),R01(bd.y,.62,.85)*.35*nb); } if(uSeason>2.5) gc=mix(gc,L(vec3(150.,140.,112.)),.85); else if(uSeason>1.5) gc=mix(gc,L(vec3(150.,134.,70.)),.5); return gc; }
vec3 ground(vec3 N,vec4 n0,vec4 n1,vec4 n2){
  vec2 q=vec2(vP.x+uR,uR-vP.y)/(2.*uR); vec3 a=texture(uGa,q).rgb,b=texture(uGb,q).rgb; float px=max(fwidth(vP.x),fwidth(vP.y))*.7; vec3 da=(a*255.-128.)/127.*6., db=(b*255.-128.)/127.*6.; float j=(n1.y-.5)*.5; gSkyVis=b.b;
  vec2 bl=vP.xy/vec2(.6,.3); bl.x+=.5*mod(floor(bl.y),2.); float ba=1.-R01(max(fwidth(bl.x),fwidth(bl.y)),.10,.38); vec2 be=fract(bl); vec3 c=mix(L(vec3(150.,146.,138.)),L(vec3(170.,164.,154.)),n0.x)*mix(1.,mix(.84,1.08,h1(floor(bl)))*mix(.7,1.,step(.05,be.x)*step(.09,be.y)),ba);
  vec3 so=mix(L(vec3(180.,165.,142.)),L(vec3(158.,143.,121.)),n0.x)*(.86+.28*mix(n2.z,.5,R01(px,.02,.2))); so=mix(so,L(vec3(120.,122.,74.)),R01(n0.y,.62,.82)*.35); c=mix(c,so,smoothstep(-px,px,db.g+j));
  vec3 pq=db.g>0.?vec3(vP.xy/7.6,0.):vec3(vP.xy/9.,1.); vec4 sl=textureGrad(uPav,pq,dFdx(vP.xy)/10.,dFdy(vP.xy)/10.); sl.rgb=mix(sl.rgb,textureLod(uPav,vec3(pq.xy,pq.z),9.).rgb,R01(px,.08,.5)); sl.rgb*=mix(.86,1.12,R01(n0.x,.25,.8)); { float gl=dot(sl.rgb,vec3(.3,.59,.11)); if(db.g<=0.) sl.rgb=mix(sl.rgb,vec3(gl)*vec3(1.01,1.,.97),.65)*.88; } c=mix(c,sl.rgb*(db.g>0.?.80:.66),smoothstep(-px,px,db.r)); 
  float gr=smoothstep(-px,px,da.g+j*1.4); vec3 gc=sward(n0,n1,n2,px); c=mix(c,gc,gr);
  float cu=smoothstep(.28+px,.28,abs(da.r+.28))*(1.-R01(px,.3,1.2)); c=mix(c,L(vec3(172.,168.,160.)),cu*.6); float ro=smoothstep(-px,px,da.r); vec3 as=mix(L(vec3(84.,84.,86.)),L(vec3(108.,106.,104.)),n0.y)*(.82+.36*mix(n2.z,.5,R01(px,.03,.3))); as=mix(as,L(vec3(64.,64.,66.)),R01(n1.x,.6,.8)*.4); c=mix(c,as,ro);
  float ed=smoothstep(.34+px,.34,abs(da.b+.30))*(1.-R01(px,.4,1.4)); c=mix(c,L(vec3(176.,170.,158.)),ed*.8); float wa=smoothstep(-px,px,da.b); if(wa>0.){ c=mix(c,mix(L(vec3(58.,72.,44.)),L(vec3(34.,60.,62.)),uSea),wa); gMirror=wa*.62; } gH=mix(n2.z*.012+n1.y*.03,(n1.w+n1.y)*.02*(1.-.75*R01(px,.05,.6)),wa); gHs=1.-R01(px,.2,1.5); gRough=mix(.94,.08,wa); float sp=smoothstep(.80-.14*gr,.64-.14*gr,N.z+(n0.x-.5)*.12)*(1.-wa)*(1.-ro); if(sp>.01){ float h0=gH,hs=gHs; vec3 k=cliff(L(vec3(120.,112.,100.)),N,n1,n2); c=mix(c,k,sp); gH=mix(h0,gH,sp); gHs=mix(hs,1.,sp); } return c*.92; }
vec3 gN=vec3(0.,0.,1.);
vec3 dColor(vec3 N){
  int kd=int(vA.w+.5); float r=vB.w; vec3 aN=abs(N); vec2 q=aN.z>.6?vP.xy:aN.x>aN.y?vP.yz:vP.xz; vec2 qs=aN.z>.6?vP.xy:vec2(aN.x>aN.y?vP.y:vP.x,vP.z*.09);
  vec4 n0=texture(uNz,q*.021), n1=texture(uNz,q*.13+.37), n2=texture(uNz,q*.9+.11), st=texture(uNz,qs*.23); vec3 c=vA.rgb;
  if(kd==0||kd==14||kd==10){
    float ht=.5; if(vB.x>=0.){ vec4 t=texture(uTex,vec3(vQ.x,1.-vQ.y,vB.x)); c=t.rgb; ht=(t.a-.4314)/.5686; if(kd==10){ vec3 vd=normalize(vec3(cameraPosition.x,-cameraPosition.z,cameraPosition.y)-vP), fn=normalize(cross(dFdx(vP),dFdy(vP))); float lod=log2(max(max(fwidth(vQ.x),fwidth(vQ.y))*1024.,1.)); float cut=(uSeason>2.5&&vB.y<.5?.80:.46)-lod*.045; if(ht<cut||abs(dot(fn,vd))<.18) discard; c*=.50+.55*r; c=mix(c,vec3(dot(c,vec3(.3,.6,.1))),.22); if(vB.y<.5) c=dSeason(fract(r*3.7),c); else if(uSeason>2.5) c*=.8; gRough=.72; if(uRef<.5) c=max(mix(vec3(dot(c,vec3(.3,.6,.1))),c,1.7),0.)*vec3(1.85,1.80,.80); return c*(.75+.5*n0.x); } c*=vB.y>0.?.95:.80; }
    if(kd==14){ gH=ht*.03; gHs=1.; c=mix(c,L(vec3(112.,104.,94.)),R01(n1.x,.55,.8)*.5)*(.75+.5*n2.z)*.75; gRough=.86; return c; }
    c*=mix(.88,1.12,r); float g=dot(c,vec3(.2126,.7152,.0722)); c=mix(c,.5*(vec3(g)+L(vec3(150.,140.,124.))),R01(n1.x,.35,.8)*.13); c*=mix(.80,1.16,R01(n0.y,.25,.75));
    c=mix(c,L(vec3(66.,58.,50.)),R01(st.y,.56,.84)*.34*(1.-aN.z)); c=mix(c,L(vec3(150.,128.,108.)),R01(n1.y,.6,.9)*.12); c=mix(c,L(vec3(70.,60.,52.)),R01(n2.x,.62,.86)*.26); gH=n2.z*.0012+(ht-.5)*.03; gHs=1.; gRough=.62+.2*n1.y; return c; }
  if(kd==1||kd==2||kd==13){
    float along=vQ.x,row=r,k=1.; if(kd==13){ row=fract(floor(vQ.y)*.377+r); float cx=fract(vQ.y), px=fwidth(vQ.y), w=abs(cx-.5)*2., cv=smoothstep(.57,.53,w), fade=mix(1.-R01(px,.18,.55),1.-R01(px,2.,5.),uRef); vec3 e1=dFdx(vP),e2=dFdy(vP),r1=cross(e2,N),r2=cross(N,e1); vec3 gr=(dFdx(vQ.y)*r1+dFdy(vQ.y)*r2)/max(abs(dot(e1,r1)),1e-9)*sign(dot(e1,r1)); if(fade>0.&&dot(gr,gr)>1e-9){ gFlat=N; gRowT=normalize(gr); float s=(cx-.5)*PITCH, u=clamp(s/COVER,-.985,.985), sl=cv>.5?-u/sqrt(1.-u*u):-(fract(cx)-step(.5,cx))*1.1; gRow=s; gRowH=cv>.5?.045+COVER*sqrt(1.-u*u):0.; gN=normalize(N-gRowT*clamp(sl,-3.,3.)*fade); } k=mix(.62,mix(mix(.30,.34,uRef),1.46,cv),fade); }
    float id=floor(along),f=fract(along),h=h1(vec2(id,row*61.)); float pa=fwidth(along), jf=1.-R01(pa,.25,.7); c*=mix(.80,1.16,h*jf+.5*(1.-jf)); c=mix(c,L(vec3(128.,126.,122.)),step(.94,h)*.5*jf); c=mix(c,L(vec3(42.,43.,47.)),step(h,.05)*.6*jf); float j=smoothstep(.0,.05,f)*smoothstep(1.,.93,f); c*=mix(1.,mix(.40,1.,j),jf); if(kd!=13){ gH=(f*.010-(1.-j)*.006)*jf; gHs=1.; }
    c=mix(c,L(vec3(120.,119.,117.)),R01(n0.x,.4,.75)*.35); c=mix(c,L(vec3(148.,146.,140.)),R01(n2.y,.58,.85)*.42); c=mix(c,L(vec3(46.)),R01(n1.y,.55,.82)*.45); gRough=.52+.25*n1.x; return c*k*(kd==2?.34:.72); }
  if(kd==3){ c=mix(c,L(vec3(160.,152.,139.)),R01(r,.45,.0)*.9); c=mix(c,L(vec3(208.,200.,184.)),R01(r,.6,1.)*.9); float r2=fract(r*7.31); c=mix(c,L(vec3(196.,176.,146.)),R01(r2,.72,1.)*.75); c=mix(c,L(vec3(146.,143.,137.)),R01(r2,.22,0.)*.7); gH=(n2.y*.5+n2.z*.5)*.010+n1.y*.012; gHs=1.; gRough=.86; return weather(c,n0,n1,n2,st,N.z)*.74; }
  if(kd==16||kd==17){ bool cut=kd==16&&vB.y>.5; vec2 b=cut?vQ/vec2(1.5,.62):kd==16?vQ/vec2(1.15,.48):vQ/vec2(.30,.075); float row=floor(b.y); b.x+=kd==16?h1(vec2(row,3.))*.9:.5*mod(row,2.); vec2 e=fract(b),id=floor(b); float w=max(fwidth(b.x),fwidth(b.y)); float f=1.-R01(w,.25,.9); float jx=kd==16?.012:.05,jy=kd==16?.03:.13; float j=smoothstep(0.,jx,min(e.x,1.-e.x))*smoothstep(0.,jy,min(e.y,1.-e.y)); float h=h1(id+7.);
    if(cut){ c*=mix(.90,1.07,h)*(.88+.24*n2.z); c=mix(c,L(vec3(150.,144.,134.)),R01(st.y,.5,.82)*.42*(1.-aN.z)); c=mix(c,L(vec3(120.,116.,108.)),R01(n1.x,.58,.85)*.28); c*=.72*mix(1.,mix(.55,1.,j),f); gH=(j*.005+n2.z*.004)*f; } else if(kd==16){ c=mix(c,L(vec3(156.,150.,140.)),R01(h,.5,.0)*.9); c=mix(c,L(vec3(206.,196.,176.)),R01(h,.6,1.)*.8); c=mix(c,L(vec3(196.,172.,140.)),step(.86,fract(h*9.1))*.6); c=weather(c,n0,n1,n2,st,N.z)*.74*mix(1.,mix(.42,1.,j),f); gH=(j*.007+n2.z*.006+(h-.5)*.004)*f; } else { c=(vB.y>.5?c*mix(.78,1.18,h):mix(L(vec3(132.,122.,112.)),L(vec3(96.,84.,76.)),h))*mix(1.,mix(1.35,1.,j),f)*(.8+.4*n2.z); c=mix(c,L(vec3(70.,64.,58.)),R01(st.y,.5,.8)*.4); gH=j*.004*f; } gHs=1.; gRough=.88; return c; }
  if(kd==18){ float u=vQ.x/.28; float e=fract(u); c*=mix(.8,1.15,h1(vec2(floor(u),2.)))*mix(.35,1.,smoothstep(0.,.05,min(e,1.-e)))*mix(.8,1.15,n2.x); gRough=.7; return c; }
  if(kd==19){ float v=vQ.y/.062; float e=fract(v); float f=1.-R01(fwidth(v),.3,.9); c*=mix(.62,mix(.32,1.,smoothstep(.05,.3,e)),f)*mix(.8,1.2,h1(vec2(floor(v),floor(vQ.x/.3)))); c=mix(c,L(vec3(150.,146.,138.)),R01(n2.y,.6,.85)*.4); gH=e*.012*f; gHs=1.; gRough=.7; return c; }
  if(kd==20){ float e=abs(fract(vQ.x)-.5)*2., f=1.-R01(fwidth(vQ.x),.3,.9); float up=sqrt(max(0.,1.-pow(e/.6,2.))); c*=mix(.7,mix(.34,1.05,smoothstep(.62,.54,e)*up),f); c=mix(c,mix(L(vec3(190.,92.,58.)),L(vec3(90.,120.,150.)),step(.90,vQ.y)),step(.80,vQ.y)*smoothstep(.62,.54,e)*.7); gH=up*.06*f; gHs=1.; gRough=.7; return c; }
  if(kd==6||kd==7){ vec4 t=texture(uPav,vec3(vP.xy*(kd==6?1./7.6:1./9.),kd==6?0.:1.)); c=t.rgb; c*=mix(.80,1.14,R01(n0.x,.25,.8)); c=mix(c,L(vec3(150.,132.,104.)),R01(n0.y,.55,.85)*.30); c=mix(c,vec3(dot(c,vec3(.33))),kd==6?.25:.62); gH=(t.a-.4314)/.5686*.018; gHs=1.; gRough=.9; return c*(kd==6?.76:.72); }
  if(kd==8){ vec2 g=vP.xy/.43,f=fract(g); float e=min(min(f.x,1.-f.x),min(f.y,1.-f.y)); c*=mix(.8,1.25,h1(floor(g)))*mix(.5,1.,smoothstep(.0,.04,e)); return mix(c,L(vec3(134.,128.,118.)),R01(n1.x,.4,.8)*.5); }
  if(kd==4){ c=mix(c,L(vec3(180.,172.,158.)),R01(n1.x,.3,.75)*.8); c=mix(c,L(vec3(112.,106.,96.)),R01(st.y,.42,.78)*.68*(1.-aN.z)); c=mix(c,L(vec3(120.,113.,102.)),R01(n1.y,.45,.8)*.4); c=mix(c,L(vec3(96.,92.,84.)),R01(n2.y,.60,.86)*.35); gH=n2.y*.004; gHs=1.; gRough=.9; return c*.74; }
  if(kd==5){ c=mix(c,c*.72,R01(n1.x,.35,.7)); gRough=.95; return c*(.8+.4*n2.z); }
  if(kd==9){ vec3 lc=texture(uGc,vec2(vP.x+9000.,9000.-vP.y)/18000.).rgb; vec4 a=texture(uNz,vP.xy*.0041),b=texture(uNz,vP.xy*.031),d=texture(uNz,vP.xy*.012); float j=(b.y-.5)*.5, tr=R01(lc.r+j,.42,.58), bu=R01(lc.g+j*.6,.40,.60), wa=R01(lc.b,.45,.55);
    vec3 t=mix(L(vec3(24.,38.,22.)),L(vec3(44.,60.,32.)),R01(a.x,.35,.7)); if(uSeason>2.5) t=mix(t*1.25,L(vec3(104.,90.,74.)),.12+.76*R01(a.z*.6+b.x*.4,.40,.56)); else if(uSeason>1.5) t=mix(t,mix(L(vec3(150.,92.,40.)),L(vec3(120.,52.,30.)),b.x),.55); else if(uSeason<.5) t=mix(t,L(vec3(96.,116.,60.)),.5); float pf=1.-R01(max(fwidth(vP.x),fwidth(vP.y))/9.,.22,.75); vec2 cr=pf>0.?crowns(vP.xy/9.+n2.xy*.10):vec2(.6,.5); t*=mix(1.,mix(.72,1.38,cr.y)*mix(.30,1.12,smoothstep(.15,.75,cr.x)),pf); t=mix(t,L(vec3(150.,142.,130.))*(.5+.9*b.y),R01(N.z,.80,.62)*R01(a.y,.42,.62)*.9);
    vec3 f=mix(L(vec3(104.,110.,66.)),L(vec3(138.,130.,92.)),R01(d.x,.35,.65))*(.7+.6*b.y); if(uSeason>2.5) f=mix(f,L(vec3(150.,134.,104.)),.8); else if(uSeason>1.5) f=mix(f,L(vec3(176.,146.,72.)),.6);
    vec3 u=mix(L(vec3(128.,124.,118.)),L(vec3(86.,86.,86.)),R01(d.z,.3,.7)); vec2 cq=vP.xy/22.; float ch=h1(floor(cq)); float cf=1.-R01(max(fwidth(cq.x),fwidth(cq.y)),.3,1.4); u=mix(u,mix(L(vec3(74.,96.,80.)),L(vec3(168.,160.,150.)),step(.4,ch)),step(.5,fract(ch*7.))*.55*cf); u=mix(u,L(vec3(56.,70.,42.)),R01(b.y,.56,.66)*.55);
    c=mix(f,u*.8,bu); c=mix(c,t,tr); gH=mix(b.y*5.,cr.x*5.5,pf)*tr; if(wa>0.){ c=mix(c,mix(L(vec3(58.,72.,44.)),L(vec3(34.,60.,62.)),uSea),wa); gMirror=wa*.62; gH=mix(gH,(n1.w+n1.y)*.02*(1.-.75*R01(max(fwidth(vP.x),fwidth(vP.y))*.7,.05,.6)),wa); } gHs=1.; gRough=mix(1.,.08,wa); return c; }
  if(kd==11){ gRough=.5; return c*(.7+.6*n2.x); }
  if(kd==12){ c=mix(c,L(vec3(62.,61.,57.)),R01(n2.x,.4,.7)); c=mix(c,L(vec3(132.,128.,106.)),R01(n2.y,.62,.8)*.6); gH=n2.z*.006; gHs=1.; gRough=.88; return c; }
  if(kd==21) return facade(c,r,n1,st);
  if(kd==22){ c*=mix(.78,1.16,r)*(.8+.4*n1.x); c=mix(c,L(vec3(120.,116.,108.)),R01(n0.y,.5,.8)*.5); c=mix(c,c*.6,R01(n1.y,.55,.8)*.5); gRough=.8; return c; }
  if(kd==23) return ground(N,n0,n1,n2);
  if(kd==24){ c*=mix(.8,1.1,r)*(.86+.28*n1.x); c=mix(c,L(vec3(110.,106.,98.)),R01(st.y,.5,.8)*.5*(1.-aN.z)); gRough=vB.y>.5?.42:.82; gMirror=vB.y>.5?.12:0.; if(vB.y>1.5){ gMetal=c*1.5; gMirror=0.; gRough=.34; c*=.42; } return c; }
  if(kd==25){ gMirror=.9; gRough=.06; gH=(n1.w+n1.y)*.03; gHs=1.; return c; }
  if(kd==26){ gMirror=.8; gRough=.08; if(vB.y>.5){ float lf=R01(texture(uNz,vec2(vP.x+vP.y,vP.z)*.055).x*.6+n1.y*.4,.40,.62)*(1.-.75*aN.z); c=mix(c*mix(.86,1.1,r),L(vec3(74.,98.,62.)),lf*.42); gMirror=.62; gRough=.12; } return c; }
  if(kd==27) return cliff(c,N,n1,n2);
  if(kd==34){ vec2 b=vQ/vec2(.92,.60), id=floor(b), f=b-id, w=id; float d1=9., d2=9., px=max(fwidth(b.x),fwidth(b.y)); for(int i=-1;i<=1;i++) for(int k=-1;k<=1;k++){ vec2 g=vec2(float(i),float(k)), r=g+.14+.72*vec2(h1(id+g),h1(id+g+31.7))-f; float d=dot(r,r); if(d<d1){ d2=d1; d1=d; w=id+g; } else d2=min(d2,d); }
    float n=1.-R01(px,.18,.8), e=sqrt(d2)-sqrt(d1), j=smoothstep(.02,.15,e), h=h1(w+7.); c=mix(c,L(vec3(140.,132.,120.)),R01(h,.45,.0)*.85); c=mix(c,L(vec3(200.,188.,166.)),R01(h,.65,1.)*.7); c=mix(c,L(vec3(176.,150.,120.)),step(.84,fract(h*9.1))*.5); c=weather(c,n0,n1,n2,st,N.z)*.80*mix(1.,mix(.34,1.,j)*(.86+.14*smoothstep(.0,.5,e)),n); gH=(min(e,.42)*.05*j+n2.z*.008)*n; gHs=1.; gRough=.9; return c; }
  if(kd==30){ vec4 f=texture(uNz,vec2((vP.x+vP.y)*.55,vP.z*.035)), g=texture(uNz,vec2((vP.x+vP.y)*1.7,vP.z*.09)); float w=f.y*.6+g.y*.4; c=mix(L(vec3(120.,142.,142.)),c,smoothstep(.34,.54,w)); gH=w*.12; gHs=1.; gRough=.5; return c; }
  if(kd==31){ float px=max(fwidth(vP.x),fwidth(vP.y))*.7; gH=n2.z*.012+n1.y*.03; gHs=1.-R01(px,.2,1.5); gRough=.94; return sward(texture(uNz,vP.xy*.021),texture(uNz,vP.xy*.13+.37),texture(uNz,vP.xy*.9+.11),px)*.92; }
  if(kd==32){ float m=texture(uNz,vec2(atan(N.y,N.x)*.16+r,vP.z*.55)).y, w=texture(uNz,vec2(r*3.,vP.z*.10)).x; c=mix(c,L(vec3(52.,48.,44.)),smoothstep(.60,.70,m)*.85); c=mix(c,L(vec3(196.,176.,150.)),R01(w,.55,.8)*.4); gRough=.8; return c*.92; }
  if(kd==33){ vec2 g=vQ*3.+r*17., i=floor(g), f=fract(g)-.5; float a=h1(i),b=h1(i+9.3); f-=(vec2(a,b)-.5)*.34; float d=length(f), pe=.30+.05*cos(5.*atan(f.y,f.x)+a*6.3); float far=R01(fwidth(g.x),.25,.8); bool tree=vB.y>.5; if(length(vQ-.5)*2.+(h1(floor(vQ*7.+r*31.))-.5)*.55>1.) discard; if(far<.5&&d>pe||b<.18) discard; if(uSeason>2.5&&(!tree||b<.86)) discard; if(tree&&uSeason>.5){ gRough=.8; return dSeason(fract(r*3.7),L(vec3(72.,90.,42.)))*mix(.7,1.15,a); } c*=mix(.72,1.12,a); c=mix(L(vec3(214.,178.,60.)),c,smoothstep(.05,.10,d)); gRough=.8; return c; }
  if(kd==28){ vec4 f=texture(uNz,vQ*vec2(3.1,.22)), g=texture(uNz,vQ*vec2(9.7,.5)+.3); float n=1.-R01(fwidth(vQ.x),.02,.2); c*=mix(.86,mix(.55,1.25,f.z*.6+g.z*.4),n)*(.8+.4*n1.x); c=mix(c,L(vec3(112.,96.,74.)),R01(n0.y,.45,.8)*.5); gH=(f.z-.5)*.03*n; gHs=1.; gRough=.96; return c; }
  if(kd==29){ vec2 b=vec2(atan(N.y,N.x)*0.+dot(vP.xy,vec2(.8,.6)),vP.z+dot(vP.xy,vec2(-.6,.8))*.35)/vec2(2.4,1.3); vec2 e=fract(b); float f=1.-R01(max(fwidth(b.x),fwidth(b.y)),.12,.5); float j=smoothstep(0.,.02,min(e.x,1.-e.x))*smoothstep(0.,.035,min(e.y,1.-e.y)); c*=mix(1.,mix(.45,1.,j)*mix(.9,1.08,h1(floor(b))),f)*(.9+.2*n1.x)*.8; gMirror=.25; gRough=.42; return c; }
  gRough=.45; return c; }`;
const normal = /* glsl */ `if(gHs>0.) gN=normalize(mix(gN,dBump(gN,gH),gHs)); normal=normalize((viewMatrix*vec4(gN.x,gN.z,-gN.y,0.)).xyz);`;
const light = /* glsl */ `{ int kq=int(vA.w+.5); vec2 e=vL; if(kq==23) e=vec2(gSkyVis,.02); vec3 amb=uSky*e.x*(1.-uRef)+uGnd*e.y+(uSky*.28+uGnd*.55)*.20*max(0.,1.-e.x-e.y); if(kq==0) amb*=.86; if(uRef<.5&&(kq==10||kq==33)) amb=amb*1.7+uSky*vec3(.10,.13,.03); if(uNight>0.){ float lit=kq==23||kq==9||kq==10||kq==27||kq==30?.10:kq==21?.08:kq==22?.20:1.; amb+=uNight*lit*vec3(.50,.31,.145)*(e.y+.05); } irradiance+=amb*PI;
 vec3 V=normalize(cameraPosition-vec3(vP.x,vP.z,-vP.y)); V=vec3(V.x,-V.z,V.y); float F=.04+.96*pow(1.-max(dot(V,gN),0.),5.); vec3 Rr=reflect(-V,gN); vec3 sk=Rr.z>0.?dSky(normalize(Rr)):uHaze*.35; float open=clamp(e.x*1.6,0.,1.); if(kq!=10) reflectedLight.indirectSpecular+=mix(uSky,sk,step(.01,gMirror))*F*mix((1.-gRough)*1.1*e.x,open*min(1.,gMirror*1.35),step(.01,gMirror)); reflectedLight.indirectSpecular+=gMetal*mix(uGnd*1.5,dSky(normalize(vec3(Rr.xy,max(Rr.z,.02))))*.75+uSky*.35,smoothstep(-.25,.35,Rr.z))*(.35+.65*open); reflectedLight.indirectDiffuse+=gGlow*vec3(.30,.175,.075); }`;
const output = /* glsl */ `#ifdef OPAQUE
 diffuseColor.a=1.;
#endif
 { float d=length(vViewPosition); outgoingLight=mix(uHaze*.8,outgoingLight,exp(-d/11000.)); gl_FragColor=vec4(uRef>.5?outgoingLight:dGrade(outgoingLight),1.); }`;
const dome = /* glsl */ `varying vec3 d; uniform float uEV,uRef; uniform vec3 uSky,uHaze; uniform sampler2D uSkyMap; ${GRADE} void main(){ vec3 n=normalize(d), c=dSky(vec3(n.x,-n.z,n.y)); gl_FragColor=vec4(uRef>.5?c:dGrade(c),1.); }`;
/** The mean of the exposures, graded and sharpened the way a camera does. */
const show = /* glsl */ `varying vec2 vUv; uniform sampler2D t; uniform float uEV,uCount; uniform vec3 uSky,uHaze; uniform sampler2D uSkyMap; ${GRADE}
vec3 at(vec2 o){ return dGrade(texture2D(t,vUv+o/vec2(textureSize(t,0))).rgb/uCount); }
void main(){ vec3 c=at(vec2(0.)), b=(at(vec2(1.,0.))+at(vec2(-1.,0.))+at(vec2(0.,1.))+at(vec2(0.,-1.)))*.25; c+=clamp((c-b)*.45,-.12,.12); float n=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453); gl_FragColor=vec4(clamp(c,0.,1.)+(n-.5)/255.,1.); }`;
export const SURFACE_GLSL = { grade: GRADE, tint: TINT, season: SEASON, vertexHead, vertexBody, fragmentHead, normal, light, output, dome, show };
