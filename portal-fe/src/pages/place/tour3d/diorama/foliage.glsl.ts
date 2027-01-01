/**
 * Trees drawn from pictures of scanned trees, taken from 64 directions of the upper half sphere (scripts/diorama/trees.py).
 * A quad faces the eye; every pixel picks one of the four nearest pictures at random, in proportion to its nearness, and
 * finds the point of the tree it shows from the recorded depth. Tree frame: origin at the foot, z up, metres.
 */
const FRAMES = /* glsl */ `
#define VIEWS 8.
vec3 tDir(vec2 g){ vec2 e=g/(VIEWS-1.)*2.-1.; vec2 p=vec2(e.x+e.y,e.x-e.y)*.5; return normalize(vec3(p,1.-abs(p.x)-abs(p.y))); }
vec2 tGrid(vec3 d){ d.z=max(d.z,0.); vec2 p=d.xy/(abs(d.x)+abs(d.y)+d.z); return (vec2(p.x+p.y,p.x-p.y)*.5+.5)*(VIEWS-1.); }
void tBasis(vec3 d,out vec3 u,out vec3 v){ vec2 h=length(d.xy)>1e-4?normalize(vec2(-d.y,d.x)):vec2(1.,0.); u=vec3(h,0.); v=cross(d,u); }
vec2 tHalf(float dz){ float s=sqrt(max(0.,1.-dz*dz)); return vec2(uTree.y,min(uTree.x,uTree.y*dz+.5*s))*uTree.z; }`;
/** uTree: radius and half width as shares of the height, then the height in metres. */
const vertexHead = /* glsl */ `
uniform vec3 uTree; varying vec3 vQ3; flat varying vec3 vEye; flat varying vec4 vWhich; flat varying mat4 vTo; flat varying vec2 vDepth; varying vec2 vCorner;
${FRAMES}`;
const vertexBody = /* glsl */ `vec3 transformed=position;
 { mat4 im=modelMatrix*instanceMatrix, back=inverse(im); vec3 C=vec3(0.,0.,uTree.z*.5), d; bool flatView=projectionMatrix[3][3]>.5;
 if(flatView){ d=normalize(mat3(back)*vec3(viewMatrix[0][2],viewMatrix[1][2],viewMatrix[2][2])); vEye=d; } else { vEye=(back*vec4(cameraPosition,1.)).xyz; d=normalize(vEye-C); }
 vec3 f=d; f.z=max(f.z,0.); f=normalize(f); vec3 u,v; tBasis(d,u,v); vec2 h=tHalf(abs(d.z))*1.04; vQ3=C+u*position.x*h.x+v*position.y*h.y; vCorner=position.xy*.5+.5;
 float r=fract(sin(dot(im[3].xyz,vec3(12.99,78.23,37.7)))*4375.5); vWhich=vec4(tGrid(f),flatView?1.:0.,r); vTo=im; vDepth=flatView?vec2(projectionMatrix[2][2],projectionMatrix[3][2]):vec2(projectionMatrix[2][2],projectionMatrix[3][2]); transformed=vQ3;
 // A picture holds no detail for an eye among the leaves: a crown this near is left out.
 if(!flatView&&length((vEye-C)/vec3(uTree.yy,.5))<3.*uTree.z) transformed=vec3(0.); }`;
const fragmentHead = /* glsl */ `
uniform vec3 uTree; uniform sampler2D uPicture,uShape; uniform float uShot; varying vec3 vQ3; flat varying vec3 vEye; flat varying vec4 vWhich; flat varying mat4 vTo; flat varying vec2 vDepth; varying vec2 vCorner;
${FRAMES}
vec3 tPoint; vec3 tNormal; vec3 tFrame;
float tRandom(float k){ vec2 p=floor(gl_FragCoord.xy)+k*vec2(17.,59.); return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))+uShot*(.61803399+k*.1370)); }
float tHash(vec2 p){ return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5453); }
vec4 tLook(){
  // Metres that one pixel covers. Where the picture would be enlarged, crisp leaves are drawn from the picture's colours, because the picture itself holds none that small.
  float metre=max(length(dFdx(vQ3)),length(dFdy(vQ3))), texel=vWhich.z>.5?9.:metre*128./(uTree.y*uTree.z), near=smoothstep(1.35,.85,texel);
  vec2 g0=floor(min(vWhich.xy,vec2(VIEWS-1.001))), f=mix(vWhich.xy-g0,smoothstep(.42,.58,vWhich.xy-g0),near), g=g0+step(vec2(tRandom(0.),tRandom(1.)),f); vec3 d=tDir(g),u,v; tBasis(d,u,v); vec2 h=tHalf(d.z);
  vec3 C=vec3(0.,0.,uTree.z*.5), o=vWhich.z>.5?vQ3+vEye*uTree.z*2.:vEye, w=normalize(vQ3-o); float facing=min(dot(w,d),-.15); vec3 p=o+w*(dot(C-o,d)/facing)-C;
  vec2 gx=dFdx(vCorner)/VIEWS, gy=dFdy(vCorner)/VIEWS; float big=max(length(gx),length(gy)), most=1./VIEWS/12.; if(big>most){ gx*=most/big; gy*=most/big; }
  vec2 cell=vec2(g.x,VIEWS-1.-g.y);
  #define ON(q) vec2(dot(q,u)/h.x*.5+.5,.5-dot(q,v)/h.y*.5)
  #define AT(q) ((cell+clamp(ON(q),.006,.994))/VIEWS)
  float soft=max(big,smoothstep(1.2,.5,big*VIEWS*256.)*14./(VIEWS*256.)); float deep=(textureGrad(uShape,AT(p),vec2(soft,0.),vec2(0.,soft)).b-.5)*2.*uTree.x*uTree.z; vec3 whole=p+w*(textureGrad(uShape,AT(p),gx,gy).b-.5)*2.*uTree.x*uTree.z/facing; p+=w*(deep/facing)*mix(1.,.08,smoothstep(1.9,1.,texel));
  vec2 at=AT(p); vec4 c=textureGrad(uPicture,at,gx,gy); vec2 on=ON(p); if(on.y<0.||abs(on.x-.5)>.5) c.a=0.; vec3 s=textureGrad(uShape,at,gx,gy).rgb; tPoint=whole+C; tFrame=d; vec2 n=s.rg*2.-1.; tNormal=vec3(n,sqrt(max(0.,1.-dot(n,n)))); if(dot(tNormal,d)<-.25) tNormal.z*=-1.; tNormal=normalize(tNormal);
  if(tRandom(3.)<near){ bool needle=uTree.y<.45; float size=needle?.26:.17, slim=needle?.11:.21; vec2 m=vec2(dot(p,u),dot(p,v)); bool found=false;
    for(int i=0;i<4&&!found;i++){ float a=.5+1.9*float(i), wide=size*(.75+.2*float(i)); mat2 turn=mat2(cos(a),sin(a),-sin(a),cos(a)); vec2 o=turn*m/wide, id=floor(o), l=fract(o)-.5; vec3 k=vec3(tHash(id+float(i)*71.+g*13.),tHash(id+float(i)*33.+19.7),tHash(id+float(i)*57.+5.1));
      l-=(k.yz-.5)*.5; vec2 centre=-l*wide*turn; float t=k.x*6.2832; l=vec2(cos(t)*l.x+sin(t)*l.y,cos(t)*l.y-sin(t)*l.x)/(.62+.5*k.y); if(abs(l.y)>slim*(1.-4.6*l.x*l.x)*(1.-.9*l.x)) continue;
      vec3 mid=p+u*centre.x+v*centre.y; vec4 leaf=textureGrad(uPicture,AT(mid),gx,gy); if(leaf.a<.25+.5*k.z||leaf.g<leaf.r*.82) continue;
      c=vec4(mix(leaf.rgb,c.rgb,.35)*(1.+.6*k.z)*(1.-.12*float(i)),1.); tNormal=normalize(tNormal+(k-.5)*.8); tPoint=mid+w*(textureGrad(uShape,AT(mid),gx,gy).b-.5+(k.z-.5)*.06)*2.*uTree.x*uTree.z/facing+C; found=true; }   // a leaf is lit as one: its own point decides whether it stands in shade
    if(!found&&c.g>c.r*.82){ c.rgb*=.75; c.a=smoothstep(.5,.72,c.a); } }
  return c; }
void tCut(float a){ if(a<=.04+.92*tRandom(2.)*mix(.75,1.,step(.5,uShot))) discard; }`;
const colour = /* glsl */ `vec4 tc=tLook(); tCut(tc.a); { float ir=vWhich.w; vec3 c=tc.rgb; float leaf=uTree.z<0.?0.:smoothstep(.0,.035,c.g-c.r); c*=(uKind<2.5?.60:1.05)+.30*fract(ir*7.7); c=mix(vec3(dot(c,vec3(.3,.6,.1))),c,.82);
  if(uKind<2.5){ vec3 s=dSeason(fract(ir*3.7),vec3(dot(c,vec3(.25,.6,.15))*1.45)); if(uSeason>=.5&&uSeason<1.5) s=c*mix(vec3(.93,1.,.86),vec3(1.22,1.08,.74),pow(fract(ir*13.3),2.)); if(uSeason<2.5) c=mix(c,s,leaf); } else if(uKind>3.5){ float y=dot(c,vec3(.3,.6,.1)); c=mix(c,y*mix(vec3(.36,.47,.20),vec3(.68,.76,.29),pow(fract(ir*13.3),1.7)),.90*leaf); } else { float y=dot(c,vec3(.3,.6,.1)); c=mix(c*vec3(.86,.98,.92),y*vec3(.74,1.30,.46),.80*step(uTree.z*.12,tPoint.z))*uPine; } diffuseColor.rgb=c; }
 gN=normalize(mat3(vTo)*tNormal); vec4 tWorld=vTo*vec4(tPoint,1.); vP=vec3(tWorld.x,-tWorld.z,tWorld.y); vec4 tView=viewMatrix*tWorld; gl_FragDepth=clamp(vWhich.z>.5?(vDepth.x*tView.z+vDepth.y)*.5+.5:(vDepth.x*tView.z+vDepth.y)/(-tView.z)*.5+.5,0.,1.);`;
/** Sky and bounce, thinner towards the inside and the underside of the crown, and what the leaves pass on to one another. */
const light = /* glsl */ `{ float up=clamp(tPoint.z/uTree.z,0.,1.); float open=.30+.66*up*up; irradiance+=(uSky*open*(1.-uRef)*(.62+.38*gN.y)+uGnd*(.75+.45*(1.-up))*(.6-.4*gN.y)+uSky*vec3(.13,.17,.09)*(uKind<2.5?1.4:2.6))*PI; }`;
/** Light that comes through the leaves from behind. A leaf turned edge-on to the sun mirrors it in white all over, which a real crown does only in specks. */
const through = /* glsl */ `reflectedLight.directDiffuse+=directLight.color*diffuseColor.rgb*vec3(1.05,1.15,.62)*RECIPROCAL_PI*(uKind<2.5?1.:.7)*clamp(.55-dot(geometryNormal,directLight.direction),0.,1.); reflectedLight.directSpecular*=.12;`;
const depth = /* glsl */ `vec4 tc=tLook(); tCut(tc.a); vec4 tView=viewMatrix*vTo*vec4(tPoint,1.); gl_FragDepth=clamp(vWhich.z>.5?(vDepth.x*tView.z+vDepth.y)*.5+.5:(vDepth.x*tView.z+vDepth.y)/(-tView.z)*.5+.5,0.,1.);`;
export const FOLIAGE_GLSL = { vertexHead, vertexBody, fragmentHead, colour, light, through, depth };
