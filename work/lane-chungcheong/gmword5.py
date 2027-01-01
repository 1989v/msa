import os
R=os.environ['LANE_ROOT']+'/portal-fe/'
p=R+'src/pages/place/tour3d/diorama/surface.glsl.ts'; t=open(p).read()
a=t.index("  if(k<76.5){ vec3 v="); b=t.index("return mix(L(vec3(186.,180.,168.)),c,g)",a)
t=t[:a]+"""  if(k<76.5){ vec3 v=normalize(cameraPosition-vec3(vP.x,vP.z,-vP.y)); float g=1.-R01(px,.008,.040); vec2 p=q/.046+(texture(uNz,q*1.7+r).xy-.5)*2.2+r*17., o=vec2(0.); for(int i=0;i<6;i++){ float e=float(i), w=e*2.4+.35; vec2 d=vec2(cos(w),sin(w)); float s=dot(p,d)*(.62+.23*e); o+=d*(h1(vec2(floor(s),e*7.+3.))-.5)*(1.15-.11*e); }
    float lit=abs(fract(o.x*1.15+o.y*.8+v.x*.7+v.y*.5+texture(uNz,q*.45+r).y*.8)*2.-1.); c=mix(L(vec3(60.,57.,53.)),L(vec3(150.,146.,137.)),smoothstep(.02,.34,lit)); c=mix(c,L(vec3(196.,191.,179.)),smoothstep(.36,.72,lit)); c=mix(c,L(vec3(255.,246.,222.)),smoothstep(.80,.90,lit)); """+t[b:]
i=t.index("// crumpled foil:"); j=t.index("\n",i); t=t[:i]+"// crumpled foil: straight creases cross, and every small face between them leans its own way"+t[j:]
open(p,'w').write(t)
p=R+'scripts/diorama/gwangjang.py'; t=open(p).read()
def s(a,b):
    global t; assert t.count(a)==1,(t.count(a),a[:90]); t=t.replace(a,b)
s("card(m,O,.0,.50,.80,.56,.3,-.010); [bx(m,(x,-.013,z),(.07,.004,.030),'packcream',T(ry=0)) for x in(-.38,.38) for z in(.76,.24)]","card(m,O,.0,.455,.80,.52,.3,-.010); [bx(m,(x,-.013,z),(.07,.004,.030),'packcream',T(ry=0)) for x in(-.38,.38) for z in(.70,.21)]")
s("card(m,O,-.23,.49,.38,.54,.6,-.010)","card(m,O,-.23,.455,.38,.50,.6,-.010)"); s("card(m,O,.21,.56,.40,.30,.9,-.010)","card(m,O,.21,.55,.40,.30,.9,-.010)")
open(p,'w').write(t)
