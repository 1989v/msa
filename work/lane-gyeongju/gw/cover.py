exec(open(__import__('os').environ['S']+'/gw/gw.py').read().split("s=dict(main=")[0])
U=unary_union([Polygon(q).buffer(0) for q,*t in under if len(t)<3]); B=unary_union(GB).difference(U); P=[g for g in getattr(B,'geoms',[B]) if g.geom_type=='Polygon' and not g.buffer(-.12).is_empty]
print('bare',round(B.area,1),'wide spots',[(round(g.centroid.x),round(g.centroid.y),round(g.area,1)) for g in sorted(P,key=lambda g:-g.area)[:12]],'over the road',round(LineString(Ew).intersection(U).length),'of it before',round(LineString(Ew).intersection(unary_union(GB)).length))
import subprocess,sys
e=[float(v) for v in subprocess.run([sys.executable,os.environ['S']+'/gw/cam.py'],capture_output=True,text=True).stdout.split('p088=')[1].split()[0].split(':')[0].lstrip('!').split(',')]
E_,T_=np.array(e[:3]),np.array(e[3:6]); g0=H(*T_[:2]); E_[2]+=g0; T_[2]+=g0; f=(T_-E_)/np.linalg.norm(T_-E_); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); k=np.tan(np.radians(46.2/2))
for px,py in((167,783),(347,785),(273,655)):
    d=f+r*(px-563)/750*k+u*(750-py)/750*k; d/=np.linalg.norm(d); t=np.arange(5,600,.2); P=E_+d*t[:,None]; h=np.array([H(a,b) for a,b in P[:,:2]]); i=int(np.argmax(P[:,2]<h)); x,y=P[i,:2]; p=Point(x,y)
    print((px,py),'at',round(x,1),round(y,1),'GB',any(g.contains(p) for g in GB),'from a hole',round(A.difference(ALL).distance(p),1),'sheets',[(c,round(Polygon(q).exterior.distance(p),1)) for q,c,*_ in under if Polygon(q).buffer(0).contains(p)],'grass',any(Polygon(q).contains(p) for q in ring(nr)))
