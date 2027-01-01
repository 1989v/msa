import os
D='../../src/pages/place/tour3d/diorama/'
def edit(f,E):
    s=open(f).read()
    for a,b,*n in E: n=n[0] if n else 1; assert s.count(a)==n,(f,s.count(a),a[:90]); s=s.replace(a,b)
    open(f,'w').write(s)
edit('parts.py',[("'nightlamp','boardyellow']","'nightlamp','boardyellow','carglass']"),("car paint and lanterns, their colours taken from the shade of the piece; yellow of sign boards","car paint and lanterns, their colours taken from the shade of the piece; yellow of sign boards, dark glass of cars")])
edit('pack.py',[("METRIC|={'weldtuff'}","METRIC|={'weldtuff'}\nMETRIC|={'nightsail'}")])
edit(D+'palette.ts',[("boardyellow: 24,","boardyellow: 24, carglass: 24,"),("boardyellow: 6,","boardyellow: 6, carglass: 46.4,"),("boardyellow: [238, 198, 34],","boardyellow: [238, 198, 34], carglass: [20, 25, 30],")])
g=open(D+'surface.glsl.ts').read()
i=g.index("  if(vB.y>45.5){ int i=int(r*8.);"); j=g.index("\n",i)
g=g[:i]+"  if(vB.y>46.2){ gRough=.06; gMirror=.34; return c; }\n  if(vB.y>45.5){ float i=r*16.; c=i<7.?L(vec3(228.,229.,227.)):i<9.5?L(vec3(150.,154.,158.)):i<11.5?L(vec3(66.,69.,74.)):i<14.?L(vec3(30.,31.,35.)):i<15.?L(vec3(38.,52.,84.)):i<15.6?L(vec3(138.,30.,32.)):L(vec3(44.,76.,128.)); gRough=.30; gMirror=.14; gCoat=.05; return c*.92; }"+g[j:]
for a,b in(("vec3 day=uSky.g*vec3(1.40,1.02,.77), n=","vec3 day=uSky.g*(vB.y>44.5?vec3(1.10,1.,1.):vec3(.97,.90,1.04)), n="),("vB.y<42.5?1.:vB.y<43.5?.80","vB.y<42.5?1.35:vB.y<43.5?.90"),("n=mix(vec3(.095,.036,.135),vec3(.026,.021,.052),smoothstep(.2,4.6,vQ.y));","n=mix(vec3(.052,.0155,.104),vec3(.015,.0095,.046),smoothstep(.1,3.4,vQ.y));")): assert g.count(a)==1,a; g=g.replace(a,b)
open(D+'surface.glsl.ts','w').write(g)
s=open('seomun.py').read(); i=s.index('def autobody('); j=s.index('def roadposts('); b=s[i:j]
def r(a,c,n=1):
    global b
    assert b.count(a)==n,(b.count(a),a[:80]); b=b.replace(a,c)
r("c=I['autopaint']; r=(k+.5)/8;","c=I['autopaint' if kind!='t' else ('zincwhite','blue','bluepaint')[k%3]]; gl_=I['carglass']; r=.5;")
r("k: number of its colour (0 white, 1 silver, 2 grey, 3 black, 4 navy, 5 red, 6 blue, 7 beige)","k: colour of a truck, 0 white, 1 and 2 blue; the others take theirs from where they stand")
r("twin(m,V,'autopaint',.95)","twin(m,V,'carglass')"); r("c,smooth=True,rnd=.95","gl_,smooth=True,rnd=.5",2); r("None,c,.95)","None,gl_,.5)")
r("tint=dict(c=(0,0,1,3,2,0,5,4),v=(0,2,3,1),t=(6,6,0))","tint=dict(c=(0,),v=(0,),t=(2,1,0,2))")
s=s[:i]+b+s[j:]
open('seomun.py','w').write(s)
edit('seomun.py',[("(0,1,2,5)[e],fine)","0,fine)"),
 ("bx(m,(0,.1,.44),(2.3,.80,.80),'zincsteel')","bx(m,(0,.1,.44),(2.3,.80,.80),'arcsteel')"),("bx(m,(0,-.48,.86),(2.34,.42,.05),'zincsteel')","bx(m,(0,-.48,.86),(2.34,.42,.05),'arcwhite'); bx(m,(0,.1,.86),(2.32,.82,.03),'arcwhite')\n        if v%2==0: rod(m,(.9,.3,.8),(.9,.3,2.25),.018,'arcwhite',4); bx(m,(.9,.28,1.95),(.46,.04,.66),'lilacwood' if v else 'cleanwhite'); fine and [bx(m,(.9,.25,2.16-.115*i),(.34,.02,.045),'rosepaint' if i==0 else 'navy') for i in range(5)]")])
