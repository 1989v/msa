p='jeondong.py'; t=open(p).read()
def sub(a,b,n=1):
    global t; assert t.count(a)>=1,(t.count(a),a[:90]); t=t.replace(a,b,n) if n else t.replace(a,b)
sub("u=front or e==(1 if d==(-1,0) else -1 if d==(1,0) else 0); pier(g,W,e*2.0,.66,[(5.95,.82),(12.95,.67),(18.05,.39)] if u else [(12.95,.62),(18.05,.38)],0. if u else 9.0,lite); u and not front and bump(g,W,e*2.0-.40,e*2.0+.40,0,.86,.90,G)",
    "u=e==(1 if d==(-1,0) else -1 if d==(1,0) else 0); pier(g,W,e*2.0,.66,[(.86,.92),(5.95,.82),(12.95,.67),(18.05,.39)] if u else [(6.4,.80),(12.95,.66),(18.05,.38)] if front else [(9.05,.64),(12.95,.62),(18.05,.38)],0. if u else 6.3 if front else 9.0,lite)")
sub("poly(g,W,rect(x-w,x+w,z,o['s']),.10,D); lattice(g,W,x-w-.02,x+w+.02,z,o['s']-.12,.02,B,lite)","poly(g,W,rect(x-w,x+w,z,o['s']-.1),-.006,D); lattice(g,W,x-w-.02,x+w+.02,z,o['s']-.12,-.006,B,lite)")
sub("I['aggregate'],.5)\n    # bank","I['gravel'],.5)\n    # bank")
a=t.index("    loft(s,[.02,.10,.30,.60]"); b=t.index("def yard(lite")
t=t[:a]+'''    loft(s,[.02,.10,.30,.60,.90],[.265,.255,.23,.205,.17],[.215,.205,.185,.165,.13],k=.04); s.two(lambda q:s.E((q*.078,.03,1.59),(.040,.070,.150),.03)); s.E((0,.075,1.60),(.095,.055,.17),.03); x,y,z=s.P[...,0],s.P[...,1],s.P[...,2]
    s.L((0,-.095,1.565),(0,-.10,1.50),.040,.022,.02); w=np.clip((1.02-z)/.35,0,1)*(np.abs(x)<.33); s.d-=(.011*w*np.abs(np.cos(np.arctan2(x,-y)*5.5+z*1.3))**1.3).astype(np.float32)   # the skirt hangs in long pleats
    q=(z-.62-.95*(x+.22))/.075; w=np.clip((.22-np.abs(x+.0))/.05,0,1)*np.clip((z-.55)/.08,0,1)*np.clip((1.36-z)/.08,0,1)*(y<0); s.d-=(.0075*w*np.abs(np.cos(np.pi*q))**1.5).astype(np.float32); s.u(s.box((0,0,.0),(.29,.25,.035),.01),.004); return s   # a cloak drawn across the chest
'''+t[b:]
a=t.index("def bar(")
t=t[:a]+'''def annex(w=18.5,d=15.,ze=7.4,rise=3.3,dormers=(0.,),lite=False):
    """two-storey brick hall behind the priests' house: windows with pale toothed surrounds, a stone eaves course and a hipped dark roof"""
    S=H.Scene(); g=S.g('b'); a,b=w/2,d/2; Q='edgewhite'; F=[(frame_y((0,-b),(0,-1)),a),(frame_y((a,0),(1,0)),b),(frame_y((0,b),(0,1)),a),(frame_y((-a,0),(-1,0)),b)]
    for i,(W,h) in enumerate(F):
        n=max(3,round(2*h/2.9)); xs=[-h+2*h*(j+.5)/n for j in range(n)]; coarse(g,W,-h,h,-.6,.7,0.); bump(g,W,-h-.04,h+.04,.7,.84,.08,G)
        for k,(z0,z1,s,t) in enumerate(((.7,4.05,1.55,3.45),(4.05,ze,4.75,6.55))):
            O=[hole(x,s,1.0,t,.16) if (k or i or abs(x)>.6 or n%2==0) else hole(x,.86,1.4,3.45,.3) for x in xs]; wall(g,W,-h,h,z0,z1,O,R,.24)
            for o in O:
                poly(g,W,shape(o),.16,'glass') if lite else sash(g,W,o,.16,2,(2,2),'white',False); bump(g,W,o['x']-o['w']/2-.18,o['x']+o['w']/2+.18,o['s']-.14,o['s'],.08,Q)
                m=int((o['t']-o['s'])/.30); [bump(g,W,*sorted((o['x']+e*o['w']/2,o['x']+e*(o['w']/2+(.30 if j%2 else .18)))),o['s']+j*.30,o['s']+j*.30+.28,.04,Q) for e in(-1,1) for j in range(1 if lite else m)]
        bump(g,W,-h-.03,h+.03,3.98,4.12,.06,Q); bump(g,W,-h-.06,h+.06,ze-.42,ze-.28,.08,Q); teeth(g,W,-h,h,ze-.24,lite,.10,.10,.2,Q); [bump(g,W,*sorted((e*h,e*(h-(.55 if j%2 else .38)))),.84+j*.32,.84+j*.32+.30,.05,Q) for e in(-1,1) for j in range(int((ze-1.3)/.32))]
    hip(g,-a,a,-b,b,ze-.1,rise,.45,'darktile','white',B_,.18); s=rise/(b+.45)
    for x in dormers: dormer_(g,F[0][0]@T((x,1.5,0)),ze+.08+1.95*s,s,lite)
    for e in(-1,1): chimney(g,e*(a-2.6),1.0,ze+1.2,ze+rise+.5,.62,.72,R)
    return S
'''+t[a:]
sub("'jeondong_yard':yard_}","'jeondong_yard':yard_,'priests_annex':lambda **k:(annex(lite=True,**k),annex(**k),[])}")
open(p,'w').write(t)
import json
L=open('landmarks.json').read(); k='{"id": "jeondong-rectory"'; assert k in L
L=L.replace(k,'{"id": "jeondong-annex-w", "name": "전동성당 교육관", "make": "priests_annex", "from": ["tour-147656", -40.4, -134.8], "face": 99.0, "args": {"w": 18.4, "d": 15.0}, "skip": ["way/425508066"], "note": "사진에 지붕과 모서리만 보여 창 배열은 추정"},\n{"id": "jeondong-annex-e", "name": "전동성당 교육관 동쪽 채", "make": "priests_annex", "from": ["tour-147656", -11.9, -130.1], "face": 99.0, "args": {"w": 30.2, "d": 14.6, "dormers": [-7.5, 7.5]}, "skip": ["way/425508018"], "note": "사진에 지붕과 모서리만 보여 창 배열은 추정"},\n'+k,1); open('landmarks.json','w').write(L)
r=json.load(open('regions/jeondong.json')); r.pop('facade',None); r.pop('height',None); json.dump(r,open('regions/jeondong.json','w'),ensure_ascii=False,indent=1)
