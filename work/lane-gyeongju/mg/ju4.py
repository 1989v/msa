import json
def ed(p,R):
    s=open(p).read()
    for a,b in R: assert s.count(a)==1,(p,s.count(a),a[:80]); s=s.replace(a,b)
    open(p,'w').write(s)
ed('../../src/pages/place/tour3d/diorama/surface.glsl.ts',[("i=floor(vQ.x*7.-sd)","i=floor(vQ.x*5.5-sd)"),("vec2((n+sd+.15)/3.5,0.)","vec2((n+sd+.12)/2.75,0.)"),("ln=.50+.16*w;","ln=.46+.16*w;"),("v/(.125*pow(","v/(.082*pow("),("q.y/(.11*sin(","q.y/(.075*sin("),("best>1.+min(px*9.,.9)) discard;","best>1.+min(px*4.,.7)) discard;"),("    c*=(.62+.62*r)*(.78+.44*lf);","    c*=(.55+.50*r)*(.78+.44*lf);")])
ed('land.py',[("L['vs']=.50+.50*up; L['vg']=.30*(1-up)   # a thin crown lets the light through","n=.55*L['n']+[0,0,.8]; L['n']=np.where(lf[:,None],n/np.linalg.norm(n,axis=1)[:,None],L['n']); L['vs']=.26+.20*up; L['vg']=.22*(1-up)   # a thin crown lets the light through")])
r=[[-60,57],[-20,60],[10,61],[44,64]]
s=dict(main=dict(at=[-27,46],r=14,h=9),infill=False,hill=True,dirt=True,radius=340,trees=9000,pine=.22,dist=150,round=True,rises=[.2,.3],
 scrub=[[[[-120,68],[-60,76],[0,78],[60,82],[110,64],[150,60],[150,120],[-120,120]],420,1.05,'broadleaved',2.0],[[[-120,-66],[-90,-46],[-40,-44],[40,-36],[110,-28],[150,-30],[160,-110],[-130,-120]],480,1.1,'broadleaved',2.0]],
 plant=[dict(line=[[-88,-43],[-47,-42],[29,-33],[72,-33],[116,-34]],off=0,step=6.5,leaf='broadleaved',scale=.72),dict(line=[[-120,66],[-73,75],[-46,73],[-3,75],[29,79],[56,79],[84,74]],off=0,step=7.5,leaf='broadleaved',scale=.85)])
json.dump(s,open('sites/tour-126223.json','w'),ensure_ascii=False,indent=1)
