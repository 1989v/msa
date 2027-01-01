"""trymake.py: build every maker of seongsu once and print its triangles"""
import sys,time,numpy as np, seongsu as Z, hanok as H
def tris(S):
    n=sum(sum(len(f)-2 for f in m.f) for m in S.m.values())
    for k,v in S.inst.items(): c=sum(len(a) for a in v); m=S.lib[k][1]; n+=c*sum(len(f)-2 for f in m.f)
    u=sum(sum(len(f)-2 for f in m[1].f) for k,m in S.lib.items()); return n,u
ring=[(0,0),(13,0),(20,12),(18,26),(6,30),(-4,20)]
A=dict(warehouserow={},archbox={},courtcomplex={},glasstower=dict(rows=[dict(q=[(0,0),(30,0),(30,20),(0,20)],h=39.,gap=[[0,.5]],stone=[1],plant=[[5,5,4,4,3]],panels=[[20,10,10,8]])]),stationviaduct=dict(n=8,shops_=[[1,4,-1]],mark=True),cornercafe={},starhouse=dict(ring=ring),
 lanefloor=dict(asphalt=[[(0,0),(10,0),(10,5),(0,5)]],walks=[[(0,6),(10,6),(10,8),(0,8)]],zebra=[[(0,1),(6,1),3,'paintwhite',None]],lines=[[(0,2),(9,2),'paintwhite',.15,3]],guide=[[(0,7),(9,7),.3]],words=[[3,3,0,3,1,'일방통행']]),streetwires=dict(lines=[[[0,0,0,1],[30,0,0,0]]],drops=[[0,0,5,5,5]]),streetlamps=dict(lamps=[[0,0,0]],signals=[[3,0,0,5]],boards=[[5,0,0,'연무장길']]))
B=dict(stationviaduct=dict(n=8,station=False))
for k,a in [*A.items(),*B.items()]:
    if len(sys.argv)>1 and k not in sys.argv[1:]: continue
    t=time.time(); F,N,p=Z.MAKE[k](**a); print(k,'far',tris(F),'near',tris(N) if N else None,len(p),round(time.time()-t,1))
