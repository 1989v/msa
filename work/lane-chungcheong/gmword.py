import os,re
R=os.environ['LANE_ROOT']+'/portal-fe/'; D=R+'src/pages/place/tour3d/diorama/'
p=D+'material.ts'; t=open(p).read()
def s(a,b,n=1):
    global t; assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
s("import { COLOUR, KIND, VARIANT, layers } from './palette';","import { drawWords } from './lettering';\nimport { COLOUR, KIND, VARIANT, layers } from './palette';")
s("  const uniforms: SurfaceUniforms = {","""  const ink = drawWords(), words = new THREE.DataTexture(ink.data, ink.width, ink.height, THREE.RedFormat);
  Object.assign(words, { magFilter: THREE.LinearFilter, minFilter: THREE.LinearMipmapLinearFilter, generateMipmaps: true, anisotropy: 8, unpackAlignment: 1, needsUpdate: true });
  const uniforms: SurfaceUniforms = {""")
s("uNz: { value: noise },","uNz: { value: noise }, uWord: { value: words },"); open(p,'w').write(t)
p=D+'surface.glsl.ts'; t=open(p).read()
a=t.index('float letterInk('); b=t.index('vec3 stallStuff('); head=t.rfind('\n',0,a)+1
NEW='''${WORD_GLSL}
const vec3 DISH[14]=vec3[14](vec3(190.,142.,66.),vec3(50.,54.,46.),vec3(150.,50.,44.),vec3(74.,50.,46.),vec3(176.,60.,38.),vec3(140.,100.,62.),vec3(170.,110.,60.),vec3(212.,196.,156.),vec3(218.,208.,184.),vec3(214.,196.,150.),vec3(196.,160.,108.),vec3(116.,70.,48.),vec3(206.,196.,168.),vec3(222.,218.,206.)); const int PRICE[14]=int[14](23,22,26,24,22,23,24,24,23,23,21,25,21,22);
float upright(inout vec2 p,float a,vec2 q){ if(dFdx(q.x)*dFdy(q.y)-dFdx(q.y)*dFdy(q.x)<0.) p.x=a-p.x; return a; } // a print whose coordinates run the other way round is turned back, so that no word reads mirrored
vec3 printed(vec2 q,float r){ // vinyl and card with the names of dishes: a heading over rows of names and prices, pictures with names, or names alone on a long strip. q.y: whole part sixteenths of width over height, rest the height
  float a=floor(q.y)/16., s=fract(r*7.31+.17); vec2 p=vec2(q.x,fract(q.y)), gx=dFdx(q), gy=dFdy(q); upright(p,a,q); int w=int(fract(r*3.7)*8.), base=int(fract(r*9.1)*14.);
  vec3 b=w<3?vec3(222.,216.,200.):w<5?vec3(206.,166.,62.):w<6?vec3(150.,52.,44.):w<7?vec3(52.,84.,66.):vec3(58.,66.,92.), k=w<2?vec3(44.,42.,42.):w<3?vec3(140.,46.,40.):w<5?vec3(52.,42.,36.):vec3(226.,218.,198.), hd=w<3?(s<.5?vec3(140.,48.,42.):vec3(54.,84.,66.)):w<5?vec3(140.,46.,38.):vec3(214.,178.,84.), hk=w<5?vec3(228.,222.,206.):vec3(60.,40.,34.), o=b;
  if(a>2.6){ float m=floor(a/2.3), cw=a/m, i=clamp(floor(p.x/cw),0.,m-1.); int n=(base+int(i))%14; float e=min(.60,cw*.84/WN[n]); return L(mix(o,k,word((p-vec2(cw*(i+.5)-WN[n]*e*.5,.5-e*.5))/e,n,gx/e,gy/e))); }
  float top=s<.50?.80:.76, hh=1.-top; if(p.y>top){ o=hd; int n=fract(r*11.3)<.55?20:base; float e=min(hh*.72,a*.84/WN[n]); return L(mix(o,hk,word((p-vec2(a*.5-WN[n]*e*.5,top+(hh-e)*.5))/e,n,gx/e,gy/e))); }
  if(s<.62||a<.5){ bool tag=a>=.5; float m=max(1.,floor(a/1.05+.25)), cw=a/m, e=tag?cw*.112:cw*.205, n=clamp(ceil(top*.62/e),2.,14.), h=top/n; e=min(e,h*.68); float i=clamp(floor(p.x/cw),0.,m-1.), j=clamp(floor((top-p.y)/h),0.,n-1.); int d=(base+1+int(i*n+j))%14, c=PRICE[d]; vec2 u=vec2(p.x-cw*i,p.y-(top-h*(j+1.))-(h-e)*.5); float x=tag?cw*.055:(cw-WN[d]*e)*.5;
    o=mix(o,k,word((u-vec2(x,0.))/e,d,gx/e,gy/e)); if(tag) o=mix(o,w<3?vec3(150.,46.,40.):k,word((u-vec2(cw*.945-WN[c]*e,0.))/e,c,gx/e,gy/e)); return L(o); }
  float n=max(1.,floor(a*1.9+.5)), cw=a/n, h=top*.5; vec2 i=vec2(clamp(floor(p.x/cw),0.,n-1.),clamp(floor(p.y/h),0.,1.)), u=p-i*vec2(cw,h); int d=(base+1+int(i.x+n*i.y))%14; float e=min(h*.17,cw*.88/WN[d]), R=min(cw*.43,h*.35), l=length(u-vec2(cw*.5,h*.62)), z=max(length(gx)+length(gy),.002)*.7;
  if(u.y>h*.25&&abs(u.x/cw-.5)<.47) o=mix(vec3(64.,48.,40.),vec3(112.,86.,66.),h1(i+r)); o=mix(o,vec3(216.,210.,196.),1.-smoothstep(R-z,R+z,l)); o=mix(o,DISH[d]*(.76+.48*texture(uNz,u*1.9+float(d)*.17).x),1.-smoothstep(R*.80-z,R*.80+z,l)); return L(mix(o,k,word((u-vec2(cw*.5-WN[d]*e*.5,h*.045))/e,d,gx/e,gy/e))); }
float goodsWord(vec2 q,float r,out vec2 p,out float a){ // what is in a box, in the middle of its side. q.x: eights in front name the word, otherwise r picks it. A side without such coordinates stays blank
  float k=floor(q.x/8.); a=floor(q.y)/16.; p=vec2(q.x-8.*k,fract(q.y)); if(a<=0.) return 0.; upright(p,a,q); int n=14+(k>0.?int(k)-1:int(fract(r*9.7)*6.)); float e=min(.44,a*.76/WN[n]); return word((p-vec2(a*.5-WN[n]*e*.5,.52-e*.5))/e,n,dFdx(q)/e,dFdy(q)/e); }
'''
t=t[:head]+NEW+t[b:]
def line(head,new):
    global t; L=t.split('\n'); i=[k for k,l in enumerate(L) if l.startswith(head)]; assert len(i)==1,(head,i); L[i[0]:i[0]+1]=new.strip('\n').split('\n'); t='\n'.join(L)
line('    if(N.z>.5){ vec2 p=vP.xy+m.xy','''
    if(N.z>.5){ float n=1.-R01(px,.002,.014), b=texture(uNz,vec2(q.x*.17,q.y*19.)).x, d=texture(uNz,vec2(q.x*.43,q.y*53.)).y; c*=mix(1.,mix(.80,1.18,R01(b*.55+d*.45,.34,.66)),n)*mix(1.26,.88,smoothstep(.10,.80,m.z)); return c*low; }   // brushed along its length, brighter towards the far end
''')
t,n=re.subn(r", d=texture\(uNz,vec2\(q\.x\*\.9\+r,q\.y\*\.7\)\+\.4\)\.z(, e=abs)",r"\1",t); assert n==1; s("*mix(.92,1.06,d); c*=1.-.60","; c*=1.-.60")
s("  if(k<73.5){ bool flat_=abs(N.z)>.45; vec2 p=flat_?vP.xy:vec2(vP.x-vP.y,vP.z*.8);","""  if(k<73.5&&abs(N.z)<.45){ float w=texture(uNz,vec2(q.x*1.1+q.y*.05+r,.37)).x*.6+texture(uNz,vec2(q.x*3.7+r,.61)).y*.4; return L(vec3(212.,212.,206.))*mix(.70,1.10,R01(w,.34,.66))*mix(.62,1.,smoothstep(.10,.80,z)); }   // a hanging sheet: one dull white, its folds upright
  if(k<73.5){ vec2 p=vP.xy;""")
# packets and cartons: a word only where the side carries its own coordinates
i=t.index("    if(abs(N.z)<.6){ float band=step(.34+.1*s,y)"); j=t.index('\n',i); t=t[:i]+"    if(abs(N.z)<.6){ vec2 p; float a, ink=goodsWord(q,r,p,a), v=a>0.?p.y:y, band=step(a>0.?.24:.34+.1*s,v)*step(v,a>0.?.80:.70); c=mix(c,d,band*.9); c=mix(c,L(s>=.35&&s<.6||s>=.8?vec3(222.,212.,190.):vec3(50.,42.,40.)),ink); c=mix(c,d*.8,step(.86,v)*step(v,.91)*n*.8); } else c*=.9;"+t[j:]
i=t.index("  if(k<75.5){"); j=t.index('\n',i); t=t[:i]+"  if(k<75.5){ vec2 p; float n=1.-R01(px,.004,.02), a, ink=goodsWord(q,r,p,a); c*=(.82+.34*texture(uNz,vec2(vP.x-vP.y,vP.z*1.9+vP.x*.3)*.7+r).x)*mix(1.,.92+.16*step(.5,fract(p.x*60.)),n*.5); c=mix(c,L(vec3(88.,50.,28.)),.86*max(ink,a>0.?step(abs(p.x-a*.5),a*.36)*step(abs(p.y-.17),.012):0.)); if(a<=0.&&N.z>.5&&abs(fract(q.x/.55+r)-.5)<.05) c*=1.14; return c*(k>75.1?.46:1.)*mix(.34,1.,smoothstep(.0,.9,z)); }"+t[j:]
i=t.index("  if(k<76.5){"); j=t.index('\n',i); t=t[:i]+"""  if(k<76.5){ vec3 v=normalize(cameraPosition-vec3(vP.x,vP.z,-vP.y)); float lit=0., g=1.-R01(px,.010,.045); for(int i=0;i<2;i++){ vec2 p=(q+(texture(uNz,q*2.3+r).xy-.5)*.05)/(i<1?.034:.019); p+=(p.x+p.y)*.366; vec2 d=floor(p), f=p-d; float h=h1(d*2.+step(f.y,f.x)+float(i)*31.); h=abs(fract(h+dot(v.xy,vec2(.9,.7))*.5)*2.-1.); lit+=(i<1?.68:.32)*h; }
    c=mix(L(vec3(58.,54.,50.)),L(vec3(188.,182.,172.)),smoothstep(.20,.42,lit)); c=mix(c,L(vec3(255.,244.,216.)),smoothstep(.56,.62,lit)); return mix(L(vec3(176.,170.,158.)),c,g)*mix(.5,1.,smoothstep(.2,.9,z)); }   // crumpled foil: small flat faces, each one either dark or full of light"""+t[j:]
s("k<76.5?.24:k<77.5","k<76.5?.62:k<77.5")
if "from './lettering'" not in t: t="import { WORD_GLSL } from './lettering';\n"+t
open(p,'w').write(t)
