import os
p=os.path.expanduser('~/.cache/msa-diorama/lane-jeju/gen_ud.py'); s=open(p).read()
def one(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
one("POND=land.ring(","""sk=slice(286,424); SK=E0.buffer(1.5).intersection(LineString(f[sk]).buffer(24)).difference(hull.buffer(-6.)).buffer(-.4).buffer(.8).simplify(.3); SK=SK if SK.geom_type=='Polygon' else max(SK.geoms,key=lambda g:g.area); edge=SK.exterior.difference(hull.buffer(.8)); edge=LineString(max(getattr(edge,'geoms',[edge]),key=lambda g:g.length)) if edge.geom_type!='LineString' else edge
from shapely.ops import linemerge
ED=SK.exterior.difference(hull.buffer(.8)); ED=linemerge(ED) if ED.geom_type!='LineString' else ED; FR=[np.array(g.interpolate(np.arange(0,g.length,3.)).tolist() if False else [g.interpolate(t).coords[0] for t in np.arange(0,g.length,3.)]).round(1).tolist() for g in getattr(ED,'geoms',[ED]) if g.length>24]; print('skirt',round(SK.area),[len(v) for v in FR])
oo=[SK.exterior.interpolate(t).coords[0] for t in np.arange(0,SK.exterior.length,7.)]; oo=[p for p in oo if hull.distance(Point(p))>.9]; ii=[(f[i]+n[i]*5.5) for i in range(286,424,3)]
put(sid,0,0,dict(id='udo-skirt',name='',make='talus',z=0,r=60,keep=1,clear=False,note='남쪽 벼랑 밑의 너럭바위. 외곽은 지도의 해안선, 높이는 추정',args=dict(ring=np.array(SK.exterior.coords).round(1).tolist()[:-1],tops=h_([(round(a,1),round(b_,1),-.5) for a,b_ in oo]+[(round(float(a),1),round(float(b_),1),3.4) for a,b_ in ii]),cell=1.9,rough=.42,blocks=[[np.array(SK.exterior.coords).round(1).tolist()[:-1],60,.6,2.8,round(sea+4,1)]],foam=[FR,1.5,round(sea+.12,2)],seed=6)))
POND=land.ring(""")
open(p,'w').write(s)
p='coast.py'; s=open(p).read()
one("        q=np.asarray(foam[0],float); t=np.gradient(q,axis=0); N=np.c_[t[:,1],-t[:,0]]; N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; m=len(q)//2; N=N if not P.contains(Point(q[m]+N[m]*2)) else -N; froth(g,q,N,foam[1],foam[2],r)\n","""        for q in (foam[0] if np.ndim(foam[0][0][0]) else [foam[0]]):
            q=np.asarray(q,float); t=np.gradient(q,axis=0); N=np.c_[t[:,1],-t[:,0]]; N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; N=N if sum(P.contains(Point(a+b*2)) for a,b in zip(q,N))<len(q)/2 else -N; froth(g,q,N,foam[1],foam[2],r)
""")
open(p,'w').write(s)
