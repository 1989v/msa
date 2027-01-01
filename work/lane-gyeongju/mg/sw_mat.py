import json
def ed(p,R):
    s=open(p).read()
    for a,b in R: assert s.count(a)==1,(p,s.count(a),a[:80]); s=s.replace(a,b)
    open(p,'w').write(s)
D='../../src/pages/place/tour3d/diorama/'
ed('parts.py',[("'gravel','sprig','bogwood']","'gravel','sprig','bogwood','zincsteel','ledline','stepgrate']")])
ed('pack.py',[("'sprig','bogwood'}","'sprig','bogwood','stepgrate'}")])
ed(D+'palette.ts',[("sprig: 36, bogwood: 35,","sprig: 36, bogwood: 35, zincsteel: 24, ledline: 24, stepgrate: 24,"),("sprig: 2, bogwood: 1,","sprig: 2, bogwood: 1, zincsteel: 3, ledline: 4, stepgrate: 5,"),("bogwood: [84, 76, 59],","bogwood: [84, 76, 59], zincsteel: [172, 176, 178], ledline: [226, 230, 232], stepgrate: [150, 153, 154],")])
ed(D+'surface.glsl.ts',[("  if(kd==24){ c*=mix(.8,1.1,r)","  if(kd==24&&vB.y>2.5){ if(vB.y>4.5){ vec2 g=fract(vQ/vec2(.034,.098)), w=fwidth(vQ)/vec2(.034,.098); float near=1.-smoothstep(.12,.45,max(w.x,w.y)), hole=step(.34,g.x)*step(.12,g.y); if(near>.5&&hole>.5) discard; c*=mix(.56,1.,near); } gRough=.46; if(vB.y>3.5&&vB.y<4.5) return c; c*=.93+.14*n2.x; gMetal=c*.55; c*=.60; return c; }   // galvanised steel, a line of lamps, a tread one can see through\n  if(kd==24){ c*=mix(.8,1.1,r)"),
 ("reflectedLight.indirectDiffuse+=gGlow*vec3(.30,.175,.075);","reflectedLight.indirectDiffuse+=gGlow*vec3(.30,.175,.075); if(kq==24&&vB.y>3.5&&vB.y<4.5) reflectedLight.indirectDiffuse+=uNight*vec3(1.5,1.6,1.75);")])
L=open('landmarks.json').read().split('\n'); i=next(k for k,l in enumerate(L) if '"spacewalk"' in l); e=L[i].rstrip().endswith(','); o=json.loads(L[i].rstrip().rstrip(','))
import land
fl=[(0,-7,30,0.),(-31,9,15,-1.5),(2,-36,13,-1.4)]; rel=land.Relief(36.06511,129.390444,450,fl); O=(-3.9,-5.1)
P=[(8,21.4,0),(20.9,9.9,0),(22.9,5.3,0),(25.6,2.5,0),(22.5,-7.4,0),(13,-.3,0),(8.8,-1.3,1),(.9,1.2,-1),(2.7,-5,0),(-6.5,3,0),(5.1,6.6,0),(.6,7,0),(11.2,-10.9,0),(12,-14.4,0),(-.2,-12.3,0),(14.3,-27.7,0),(4.2,-31.8,0),(-4.5,-20.2,0),(-4.1,11.6,0),(-17,19,0),(-26,26.2,0),(-31.6,15.8,0),(-22.6,4.8,0),(19.9,13.9,0)]
o['args']=dict(posts=[[x,y,round(float(rel.at(x+O[0],y+O[1])),1),s] for x,y,s in P]); o['from']=['tour-2784715',*O]; o['lat']=round(36.06511+O[1]/110574,7); o['lon']=round(129.390444+O[0]/(111320*0.80833),7); o.pop('flat',None); o['z']=0; o['r']=45; o['clear']=False
print(o); L[i]=json.dumps(o,ensure_ascii=False)+(',' if e else ''); open('landmarks.json','w').write('\n'.join(L)); json.load(open('landmarks.json'))
import numpy as np
v=lambda *q:[[round((x-918)/15.5+O[0],1),round((629-y)/15.5+O[1],1)] for x,y in q]
from shapely.geometry import LineString
way=lambda q,w:[[round(a,1),round(b,1)] for a,b in np.array(LineString(v(*q)).buffer(w/2,join_style='round',quad_segs=3).simplify(.25).exterior.coords)[:-1]]
f='sites/tour-2784715.json'; d=json.load(open(f)); d['flat']=[list(q) for q in fl]; d['round']=False; d.pop('round')
d['paved']=[v((800,480),(910,410),(940,460),(935,520),(945,640),(965,730),(1000,820),(1030,880),(1090,900),(955,965),(690,720),(680,690),(760,600),(800,540)),
 way([(860,440),(905,300),(960,250),(1100,250),(1290,268),(1420,315),(1560,395),(1700,490),(1800,560)],5.),way([(700,560),(650,690),(720,790),(890,975),(960,1000),(1150,940),(1290,850),(1370,720),(1430,640),(1560,580),(1660,540),(1800,570)],5.2),way([(860,440),(780,540),(690,650)],7.),
 way([(690,690),(560,735),(330,790),(160,820),(100,780),(130,730),(260,650),(420,560),(540,440)],5.),v((440,470),(520,450),(600,390),(625,320),(600,260),(560,240),(530,250),(520,290),(545,300),(490,420),(445,440)),v(*[(1470+80*np.cos(a)-12*np.sin(a),495+58*np.sin(a)+8*np.cos(a)) for a in np.linspace(0,2*np.pi,20)[:-1]])]
open(f,'w').write('{\n'+',\n'.join(f' {json.dumps(k)}: {json.dumps(v_,ensure_ascii=False)}' for k,v_ in d.items())+'\n}\n')
