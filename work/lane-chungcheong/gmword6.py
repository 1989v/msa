import os
p=os.environ['LANE_ROOT']+'/portal-fe/src/pages/place/tour3d/diorama/surface.glsl.ts'; t=open(p).read()
def s(a,b):
    global t; assert t.count(a)==1,(t.count(a),a[:90]); t=t.replace(a,b)
s("float g=1.-R01(px,.008,.040); vec2 p=q/.046+","float g=1.-R01(px,.005,.026), u=0.; vec2 p=q/.027+")
s("float s=dot(p,d)*(.62+.23*e); o+=d*(h1(vec2(floor(s),e*7.+3.))-.5)*(1.15-.11*e); }","float s=dot(p,d)*(.55+.24*e), a=h1(vec2(floor(s),e*7.+3.))-.5; o+=d*a*(1.15-.11*e); u+=(fract(s)-.5)*a; }")
s("+texture(uNz,q*.45+r).y*.8)*2.-1.);","+u*.42+texture(uNz,q*.45+r).y*.8)*2.-1.);")
s("smoothstep(.36,.72,lit)); c=mix(c,L(vec3(255.,246.,222.)),smoothstep(.80,.90,lit));","smoothstep(.30,.62,lit)); c=mix(c,L(vec3(255.,246.,222.)),smoothstep(.68,.88,lit));")
open(p,'w').write(t)
