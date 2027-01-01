import os
R=os.environ['LANE_ROOT']+'/portal-fe/'
def ed(f,*P):
    t=open(R+f).read()
    for a,b in P: assert t.count(a)==1,(t.count(a),a[:90]); t=t.replace(a,b)
    open(R+f,'w').write(t)
ed('src/pages/place/tour3d/diorama/surface.glsl.ts',
 ("c=mix(L(vec3(58.,54.,50.)),L(vec3(188.,182.,172.)),smoothstep(.20,.42,lit)); c=mix(c,L(vec3(255.,244.,216.)),smoothstep(.56,.62,lit)); return mix(L(vec3(176.,170.,158.)),c,g)","c=mix(L(vec3(104.,99.,92.)),L(vec3(156.,151.,142.)),smoothstep(.17,.23,lit)); c=mix(c,L(vec3(196.,190.,178.)),smoothstep(.36,.60,lit)); c=mix(c,L(vec3(255.,246.,222.)),smoothstep(.66,.70,lit)); return mix(L(vec3(186.,180.,168.)),c,g)"),
 ("k<76.5?.62:k<77.5","k<76.5?.50:k<77.5"),
 ("b=texture(uNz,vec2(q.x*.17,q.y*19.)).x, d=texture(uNz,vec2(q.x*.43,q.y*53.)).y; c*=mix(1.,mix(.80,1.18,","b=texture(uNz,vec2(q.x*.17,q.y*43.)).x, d=texture(uNz,vec2(q.x*.43,q.y*97.)).y; c*=mix(1.,mix(.89,1.11,"),
 ("if(a<=0.&&N.z>.5&&abs(fract(q.x/.55+r)-.5)<.05) c*=1.14;","if(a<=0.&&N.z>.5&&abs(fract(q.x/.55+r)-.5)<.05) c*=1.14; if(a<=0.&&N.z<-.5){ float y=fract(q.y/.31+.3)-.5; c*=1.-.42*(1.-smoothstep(.003,.009+px,abs(y)*.31)); c=mix(c,L(vec3(112.,58.,34.)),.75*step(abs(y-.28),.05)*step(.10,fract(q.x/.5+r))); }"))
ed('scripts/diorama/gwangjang.py',("a=round(16*w/d); quad(m,[(x-w/2,y+d/2,z+e)","quad(m,[(x-w/2,y+d/2,z+e)"),("'lanecard',[(0,a+.01),(a/16,a+.01),(a/16,a+.99),(0,a+.99)],r.random())","'lanecard',[(0,0),(w,0),(w,d),(0,d)],r.random())"))
ed('scripts/diorama/lettering.py',("MORE={',':[[(.55,.10),(.55,.02),(.42,-.10)]],","MORE={',':[[(.62,.20),(.62,.10),(.30,-.02)]],"),("def strokes(c): return HYE if c=='혜' else MORE[c] if c in MORE else letter(c)","def strokes(c): S=HYE if c=='혜' else MORE[c] if c in MORE else letter(c); return [[(x,.13+.87*z) for x,z in s] for s in S] if c.isdigit() else S   # figures stand a little higher, so that the comma has room below them"))
