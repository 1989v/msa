F='../../src/pages/place/tour3d/diorama/'
def ed(n,R):
    s=open(n).read()
    for a,b in R: assert s.count(a)==1,(n,s.count(a),a[:90]); s=s.replace(a,b)
    open(n,'w').write(s)
s=open(F+'surface.glsl.ts').read(); i=s.index("  if(kd==38){"); j=s.index("\n",i); l=s[i:j]
l2=l.replace("*.55*(1.-aN.z)","*mix(.16,.55,uTown)*(1.-aN.z)").replace("return c*.76;","return c*mix(.98,.76,uTown);"); assert l2!=l; s=s[:i]+l2+s[j:]; open(F+'surface.glsl.ts','w').write(s)
ed(F+'palette.ts',[("ocherbrick: [184, 128, 84]","ocherbrick: [212, 146, 90]")])
ed('sights.py',[
("extrude(g,G,d,I['white']); box(g,(0,0,-.3)","extrude(g,G,d,I['housepaint'],rnd=4.6/16); box(g,(0,0,-.3)"),
("box(g,(0,0,h/2-.6),(a,a,h+1.2),0,I[brick],T=W);","[g.add([W[:3,3]+T(rz=i*np.pi/2)[:3,:3]@np.array(v,float) for v in((-a/2,-a/2,-1.2),(a/2,-a/2,-1.2),(a/2,-a/2,h),(-a/2,-a/2,h))],[[0,1,2,3]],[[(i*a,-1.2),(i*a+a,-1.2),(i*a+a,h),(i*a,h)]],I[brick],.5) for i in range(4)];"),
])
s=open('place.py').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("if len(p['line'])>2]); sp['grass']=(sp.get('grass') or [])+g_;","if len(p['line'])>2]); g_=[] if sp['hillside'].get('gable') else g_; sp['grass']=(sp.get('grass') or [])+g_;")
open('place.py','w').write(s)
s=open('place.py').read(); i=s.index("gr.soften(g_,.45)"); print(s[i-60:i+40]); i=s.index("village.hillsteps(walls,rel,["); print(s[i:i+260])
import json
q=json.load(open('sites/tour-129489.json')); q.update(grass=[[30,-50,300]],paved=[[[-128,54],[-133,40],[-131,25],[-121,14],[-108,14],[-102,18],[-104,30],[-108,42],[-108.5,47.5],[-116,50.5],[-114,57],[-108,68],[-111,78],[-117,78],[-120,66],[-123,58]]],towers=False,suburbs=500,view=[-178,96,42,20,-50,-10]); q['clear']=[[-117,40,20]]
json.dump(q,open('sites/tour-129489.json','w'),ensure_ascii=False,indent=1)
