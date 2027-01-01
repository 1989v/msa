import os
p=os.environ['LANE_ROOT']+'/portal-fe/src/pages/place/tour3d/diorama/surface.glsl.ts'; t=open(p).read()
def s(a,b):
    global t; assert t.count(a)==1,(t.count(a),a[:90]); t=t.replace(a,b)
s("b=texture(uNz,vec2(q.x*.17,q.y*43.)).x, d=texture(uNz,vec2(q.x*.43,q.y*97.)).y; c*=mix(1.,mix(.89,1.11,R01(b*.55+d*.45,.34,.66)),n)","b=texture(uNz,vec2(q.x*.03,q.y*7.)).z, d=texture(uNz,vec2(q.x*.07,q.y*2.9)).z; c*=mix(1.,mix(.90,1.10,R01(b*.55+d*.45,.34,.66)),n)")
s("h=abs(fract(h+dot(v.xy,vec2(.9,.7))*.5)*2.-1.);","h=abs(fract(h+dot(v.xy,vec2(.9,.7))*.5+(f.x*(h-.3)+f.y*(.6-h))*.34)*2.-1.);")
s("c=mix(L(vec3(104.,99.,92.)),L(vec3(156.,151.,142.)),smoothstep(.17,.23,lit)); c=mix(c,L(vec3(196.,190.,178.)),smoothstep(.36,.60,lit)); c=mix(c,L(vec3(255.,246.,222.)),smoothstep(.66,.70,lit));","c=mix(L(vec3(66.,62.,57.)),L(vec3(142.,137.,128.)),smoothstep(.16,.30,lit)); c=mix(c,L(vec3(190.,184.,172.)),smoothstep(.34,.60,lit)); c=mix(c,L(vec3(255.,246.,222.)),smoothstep(.62,.70,lit));")
s("each one either dark or full of light","each one dark or full of light")
s("k<76.5?.50:k<77.5?.26:.34); }   // bulbs light","k<76.5?.50:k<77.5?.26:.34)*(1.-.68*uNight); }   // bulbs light")
open(p,'w').write(t)
