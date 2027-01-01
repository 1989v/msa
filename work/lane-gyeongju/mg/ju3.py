import re
F='../../src/pages/place/tour3d/diorama/'
def ed(p,R):
    s=open(p).read()
    for a,b in R: assert s.count(a)==1,(p,s.count(a),a[:80]); s=s.replace(a,b)
    open(p,'w').write(s)
ed('parts.py',[("'claytile','ocherbrick','blockpaver']","'claytile','ocherbrick','blockpaver','sprig','bogwood']")])
ed('place.py',[("'blossom','frond','fern')]\ndef standing","'blossom','frond','fern','sprig')]\ndef standing")])
s=open('land.py').read(); a="'bloomw','blossom','frond','fern')]); c=np.array("; assert s.count(a)==1; s=s.replace(a,"'bloomw','blossom','frond','fern','sprig')]); c=np.array(")
a="L['vg']=np.clip((1-up)*.5*np.clip(ln,0,1),0,1)\n"; assert s.count(a)==1; s=s.replace(a,a+"    if (np.asarray(L['m'])==I['sprig']).any(): L['vs']=.50+.50*up; L['vg']=.30*(1-up)   # a thin crown lets the light through\n"); open('land.py','w').write(s)
ed(F+'palette.ts',[("fern: 36, duff: 37,","fern: 36, duff: 37, sprig: 36, bogwood: 35,"),("{ ocherbrick: 1, blockpaver: 2,","{ ocherbrick: 1, blockpaver: 2, sprig: 2, bogwood: 1,"),("duff: [84, 66, 50],","duff: [84, 66, 50], sprig: [118, 140, 50], bogwood: [112, 100, 84],")])
g=F+'surface.glsl.ts'
ed(g,[("    c=mix(c,L(vec3(188.,179.,160.)),R01(k.x,.46,.70)*.75); c=mix(c,L(vec3(94.,84.,72.)),R01(k.w,.52,.78)*.6);","    bool wet=vB.y>.5; c=mix(c,L(wet?vec3(150.,139.,120.):vec3(188.,179.,160.)),R01(k.x,.46,.70)*(wet?.55:.75)); c=mix(c,L(wet?vec3(56.,48.,40.):vec3(94.,84.,72.)),R01(k.w,wet?.44:.52,.78)*(wet?.8:.6));"),
("n2.x),mo*.72);","n2.x),mo*(wet?.34:.72));"),
("  if(kd==36){ // a flat frond","""  if(kd==36&&vB.y>1.5){ // a leafy twig: ovate leaves in turn on either side of the stalk and one at the tip. It greens in spring, turns yellow and is bare in winter
    vec2 q=vec2(vQ.x*2.,abs(vQ.y*2.-1.)*.62); float sd=vQ.y>.5?.5:0., i=floor(vQ.x*7.-sd), best=9., lf=0., rib=1.;
    for(int j=0;j<3;j++){ float n=i-float(j); if(n<0.) continue; float w=h1(vec2(n+sd*9.,floor(r*31.))), an=.62+.45*w, ln=.50+.16*w; vec2 d=vec2(cos(an),sin(an)), p=q-vec2((n+sd+.15)/3.5,0.); float u=dot(p,d)/ln, v=abs(p.x*d.y-p.y*d.x); if(u<0.||u>1.) continue; float e=v/(.125*pow(sin(3.1416*pow(u,.78)),.85)+.002); if(e<best){ best=e; lf=w; rib=v; } }
    vec2 p=q-vec2(1.55,0.); float u=p.x/.45; if(u>0.&&u<1.){ float e=q.y/(.11*sin(3.1416*pow(u,.8))+.002); if(e<best){ best=e; lf=.5; rib=q.y; } }
    float px=max(fwidth(q.x),fwidth(q.y)); bool stalk=q.y<.012&&q.x<1.6; if(uSeason>2.5&&h1(vec2(floor(r*97.),i))>.10) best=9.; if(!stalk&&best>1.+min(px*9.,.9)) discard;
    c*=(.62+.62*r)*(.78+.44*lf); if(uSeason<.5) c=mix(c,L(vec3(150.,172.,62.)),.6); else if(uSeason>1.5) c=mix(c,L(vec3(196.,164.,52.)),R01(fract(r*5.3)+.25*lf,.15,.75)); if(rib<.008&&px<.02) c*=1.25; if(stalk&&best>1.) c=L(vec3(92.,78.,52.)); gRough=.62; return c*(.8+.4*n0.x); }
  if(kd==36){ // a flat frond""")])
p='sights.py'; s=open(p).read()
R=[("    def leaves(m,r,c,n,k): [tuft(m,c+r.normal(size=3)*k*[1,1,.6],r.uniform(.17,.30),'leaf',r) for _ in range(n)]\n",
"""    def leaves(m,r,P_,n):   # leafy shoots that leave the twig along its length
        for _ in range(n): u=r.uniform(.25,1.)*(len(P_)-1); j=min(int(u),len(P_)-2); q=P_[j]+(P_[j+1]-P_[j])*(u-j); d=P_[j+1]-P_[j]; d=d/np.linalg.norm(d)+r.normal(size=3)*.62; d/=np.linalg.norm(d); k=r.uniform(.17,.28); spray(m,q+d*k*[1,1,.6],d,k,r,'sprig',.8)
"""),
("top=(3.4,2.7,4.3,3.0,3.7)[v]; R=(.80,1.02,.66,.90,.74)[v]","top=(3.6,2.9,4.5,3.2,4.0)[v]; R=(.62,.76,.50,.68,.56)[v]"),
("[2.1,1.72,1.42,1.12,.96,1.06,1.0,.72]","[1.95,1.60,1.36,1.10,.96,1.08,1.0,.72]"),
("R*(.40 if far else r.uniform(.26,.36))","R*(.46 if far else r.uniform(.32,.44))"),
("if full: leaves(c,r,T_[-1],5,.26); leaves(c,r,T_[2],3,.24)","if full: leaves(c,r,T_,9)"),
("            for u in np.linspace(.22,1.,8 if far else 7):\n","            for u in np.linspace(.22,1.,8 if far else 7):   # side limbs, and twigs on those\n"),
("S.lib[f'drowned{v}wood']=('m',m); S.lib[f'drowned{v}crown']=('m',c)","S.lib[f'drowned{v}']=('m',m); S.lib[f'willowleaf{v}']=('m',c)"),
("[S.put(f'drowned{i%5}{q}',[T((x,y,0),rz=np.radians(a),s=k*h/9.5)]) for q in('wood','crown')]","[S.put(f'{q}{i%5}',[T((x,y,0),rz=np.radians(a),s=k*h/9.5)]) for q in('drowned','willowleaf')]")]
for a,b in R: assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
i=s.index('def drowned('); j=s.index('def shoredeck('); b=s[i:j].replace("'oldbark'","'bogwood'").replace("'bark'","'bogwood'"); k=s.index('\nMAKE={k:v',j); d=s[j:k].replace("I['plank'],(i*.618)","I['timber'],(i*.618)"); s=s[:i]+b+d+s[k:]; open(p,'w').write(s)
