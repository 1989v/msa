# 둘째 손질: 글자 획을 이어 그리고, 지붕 아래의 쇠와 음식 겉면, 마당 천장 유리
import os,re
import numpy as np
p='gwangjang.py'; s=open(p).read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
i=s.index("            for p,v in zip(P[:-1],P[1:]):\n                L=float(np.linalg.norm(v-p))"); j=s.index("def solid(g,W,text",i)
s=s[:i]+"            for a in ribbon(P,t*e/2): quad(g,put_(W,[(q[0],y,q[1]) for q in a]),mat)\n"+s[j:]
sub("def flat(g,W,text,x,z,e,mat,y=0.,","""def ribbon(P,h):
    \"\"\"four-cornered pieces of a stroke 2h wide along P, mitred where it bends gently and run past the corner where it bends hard\"\"\"
    P=A_([a for i,a in enumerate(P) if i==0 or np.linalg.norm(a-P[i-1])>1e-6]); n=len(P)-1
    if n<1: return []
    d=np.diff(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; k=np.c_[-d[:,1],d[:,0]]; ring=np.linalg.norm(P[0]-P[-1])<1e-6; out=[]
    def end(i,at,e):   # the two corners at the end `at` of piece i; e: -1 start, 1 finish
        o=i+e
        if ring: o%=n
        if 0<=o<n and d[i]@d[o]>.3: m=k[i]+k[o]; m=m/(m@k[i])*h; return at-m,at+m
        q=at+d[i]*e*h; return q-k[i]*h,q+k[i]*h
    for i in range(n): a,b=end(i,P[i],-1); c,f=end(i,P[i+1],1); out.append((a,c,f,b))
    return out
def flat(g,W,text,x,z,e,mat,y=0.,""")
i=s.index("def turned("); j=s.index("def southgate("); a=s[i:j]; print(a.count("'satinsteel'")); s=s[:i]+a.replace("'satinsteel'","'stallsteel'")+s[j:]
print([l[:60] for l in s.split('\n') if "'satinsteel'" in l])
sub("c(('stallsteel','stallsteel','stallsteel','signred','kraftboard'))","c(('stallsteel','stallsteel','agedpanel','kraftboard','packcream'))")
sub("['hotbulb']*6+['cleanwhite']*3+['blackmetal']*3","['hotbulb']*6+['signwhite']*3+['blackmetal']*3")
s=s.replace("'friedgold' if (j+i)%3 else 'ochrepanel'","'friedgold' if (j+i)%3 else 'friedbrown'").replace("'friedgold' if i%2 else 'ochrepanel'","'friedgold' if i%3 else 'friedbrown'").replace("'ochrepanel' if (i+j)%3==0 else 'friedgold'","'friedbrown' if (i+j)%3==0 else 'friedgold'")
# the round court
sub("grid(g,P-[0,0,.07],I['milkroof'],smooth=False,rnd=.5,flip=True)","grid(g,P-[0,0,.07],I['courtglass'],smooth=False,rnd=.5,flip=True)")
sub("grid(g,V[:,1:]-[0,0,.06],I['milkroof'],smooth=True,rnd=.7,flip=True)","grid(g,V[:,1:]-[0,0,.06],I['courtglass'],smooth=True,rnd=.7,flip=True)")
sub("grid(g,np.stack([rg(R+.3,h+.9),rg(R+.05,z0+.30)],1),I['milkroof'],smooth=True,rnd=.5)","""grid(g,np.stack([rg(R+.3,h+.9),rg(R+.3,z0+.52)],1),I['courtglass'],smooth=True,rnd=.5); grid(g,np.stack([rg(R+.26,z0+.10),rg(R+.26,z0+.34)],1),I['skypaint'],smooth=True,rnd=.5)
            fine and [rod(g,p+UP*(h+.9),p+UP*(z0+.4),.035,'postgrey',4) for p in rg(R+.24,0.)[:-1]]""")
sub("n=32 if fine else 16; t=np.linspace(0,2*np.pi,n+1); rg=","n=48 if fine else 16; t=np.linspace(0,2*np.pi,n+1); rg=")
open(p,'w').write(s)
p='parts.py'; t=open(p).read(); a="'gatebrown','gatecream']"; assert t.count(a)==1; t=t.replace(a,"'gatebrown','gatecream','friedbrown','stallsteel','courtglass']"); open(p,'w').write(t)
inv=lambda c:[int(round(float(np.interp(v,[0,12,20,37,50,68,129,172,205,255],[30,48,54,70,80,89,122,164,205,250])))) for v in c]
P=dict(signred=(160,50,44),signwhite=(216,212,202),signnavy=(42,54,92),signgreen=(42,86,66),signyellow=(206,168,76),signorange=(178,98,56),signblack=(38,36,36),litwall=(198,192,178),
 friedgold=(190,132,66),friedbrown=(132,82,46),sauceglow=(164,58,34),ricecake=(198,104,64),laverblack=(28,30,28),ricewhite=(222,216,202),herbgreen=(84,102,52),bloodsausage=(74,48,44),liverbrown=(120,84,62),soupcream=(212,196,160),packred=(148,62,54),packblue=(82,106,138),packgreen=(88,116,80),packcream=(202,188,154),packyellow=(204,168,92),kraftboard=(170,134,96),stallsteel=(176,174,168))
P={k:inv(v) for k,v in P.items()}; P.update(litbrick=[106,76,68],courtglass=[214,206,190])
p=os.environ['LANE_ROOT']+'/portal-fe/src/pages/place/tour3d/diorama/palette.ts'; t=open(p).read()
a="gatebrown: 24, gatecream: 24,"; assert t.count(a)==1; t=t.replace(a,a+" friedbrown: 24, stallsteel: 24, courtglass: 24,")
a="gatebrown: 6, gatecream: 6,"; assert t.count(a)==1; t=t.replace(a,a+" friedbrown: 41.8, stallsteel: 41.6, courtglass: 15,")
for n in('friedgold','sauceglow','herbgreen','bloodsausage','liverbrown'): assert t.count(n+': 41,')==1; t=t.replace(n+': 41,',n+': 41.8,')
for n,c in P.items():
    v=f"{n}: [{', '.join(map(str,c))}]"; t,k=re.subn(r'\b'+n+r': \[[^\]]*\]',v,t)
    if not k: a="gatecream: [218, 204, 172],"; assert t.count(a)==1; t=t.replace(a,a+' '+v+',')
open(p,'w').write(t)
p=os.environ['LANE_ROOT']+'/portal-fe/src/pages/place/tour3d/diorama/surface.glsl.ts'; t=open(p).read()
a="  if(kd==24&&vB.y>39.5){ c*=.94+.12*n2.x;"; assert t.count(a)==1
t=t.replace(a,"""  if(kd==24&&vB.y>41.55&&vB.y<41.7){ vec3 v=normalize(cameraPosition-vec3(vP.x,vP.z,-vP.y)), m=reflect(-vec3(v.x,-v.z,v.y),N); float w=texture(uNz,m.xy*.31+vP.xy*.06).x; c*=mix(.44,1.10,smoothstep(-.35,.85,m.z+(w-.5)*.9))*(.95+.08*n2.x); gRough=1.; return c; }   // steel under a roof: it shows the lit ceiling and the dark lane, no sky
  if(kd==24&&vB.y>41.7&&vB.y<41.9){ vec2 q=(vP.xy+vP.z*vec2(.73,.41))*5.; float w=texture(uNz,q).y*.6+texture(uNz,q*2.7+.3).x*.4; c*=mix(mix(.62,1.22,R01(w,.34,.66)),1.,R01(length(fwidth(q)),.05,.30)); gRough=.9; return c; }   // cooked food: browned in patches
"""+a)
a="if(kq==24&&vB.y>41.2&&vB.y<41.5) reflectedLight.directSpecular=vec3(0.); else if(kq==24&&vB.y>39.5&&vB.y<41.5)"; assert t.count(a)==1; t=t.replace(a,"if(kq==24&&vB.y>41.2&&vB.y<41.5) reflectedLight.directSpecular=vec3(0.); else if(kq==24&&vB.y>39.5&&vB.y<41.9)")
open(p,'w').write(t)
p=os.environ['S']+'/chung.py'; t=open(p).read(); a="thin=['milkroof','marketroof','agedroof'],clear=[[-152."; assert t.count(a)==1; open(p,'w').write(t.replace(a,"thin=['milkroof','marketroof','agedroof','courtglass'],clear=[[-152."))
