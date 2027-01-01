"""A town wall as a chain: curtains that follow the ground between towers and gates standing in the line. A region asks for it with `circuit`."""
import os, zlib, numpy as np
from scipy.ndimage import gaussian_filter1d
import hwaseong
def cut(q,towers,o):
    """the wall line with the outline of every tower replaced by a straight chord -> line, [(start, end, tower)] in metres along it"""
    q=np.asarray(q,float); L=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
    def along(p):
        a,b=q[:-1],q[1:]; d=b-a; t=np.clip(((p-a)*d).sum(1)/np.maximum((d*d).sum(1),1e-9),0,1); e=np.hypot(*(a+d*t[:,None]-p).T); i=int(np.argmin(e)); return L[i]+t[i]*(L[i+1]-L[i]),e[i]
    T=[]
    for t in towers:
        (a,ea),(b,eb)=along(np.add(t['from'],o)),along(np.add(t['to'],o))
        if max(ea,eb)<t.get('off',1.5) and a<b+1e-6: T.append((a,b,t))
    T.sort(key=lambda x:x[0]); at=lambda s:np.array([np.interp(s,L,q[:,0]),np.interp(s,L,q[:,1])]); out=[]; marks=[]; s=0.; n=0.
    def add(p):
        nonlocal n
        if out: n+=float(np.linalg.norm(p-out[-1]))
        if not out or np.linalg.norm(p-out[-1])>.02: out.append(p)
    for a,b,t in T:
        [add(at(x)) for x in[s]+[v for v in L if s<v<a]]; add(np.add(t['from'],o)); m=n; add(np.add(t['to'],o)); marks.append((m,n,t)); s=b
    [add(at(x)) for x in[s]+[v for v in L if v>s]]; return np.array(out),marks
def build(rel,lines,RG,R,seg=40.,step=2.6):
    """-> placements of the curtains and towers, ids of the map lines they replace"""
    out=[]; built=set(); by={l['osm']:np.asarray(l['line'],float) for l in lines}
    for r in RG:
        c=r.get('circuit')
        if not c: continue
        o=np.array(r['o']); h,t=c.get('h',4.6),.78; fl_=c.get('flags',[])
        for ln in c['lines']:   # a mapped wall, or a stretch of one
            q=by.get(ln['way']) if 'way' in ln else np.add(ln['pts'],o)
            if q is None: print('no wall line',ln['way']); continue
            'way' in ln and built.add(ln['way']); i0,i1=ln.get('span',[0,len(q)-1]); q=np.r_[np.reshape(np.add(ln['head'],o),(-1,2)) if ln.get('head') else np.zeros((0,2)),q[i0:i1+1],np.reshape(np.add(ln['tail'],o),(-1,2)) if ln.get('tail') else np.zeros((0,2))]; walk,bank=ln.get('walk',c.get('walk',3.2)),ln.get('bank',c.get('bank',7.)); p,marks=cut(q,c['towers'],o); L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; s=np.unique(np.round(np.r_[L,[x for a,b,_ in marks for x in(a,b)],np.concatenate([np.linspace(a,b,max(1,int(round((b-a)/step)))+1) for a,b in zip(L[:-1],L[1:])])],3)); s=s[np.r_[True,np.diff(s)>.03]]; P=np.c_[np.interp(s,L,p[:,0]),np.interp(s,L,p[:,1])]
            e=np.linspace(0,L[-1],max(3,int(L[-1]/1.)+1)); E=np.c_[np.interp(e,L,p[:,0]),np.interp(e,L,p[:,1])]; d=gaussian_filter1d(np.gradient(E,axis=0),1.2,axis=0,mode='nearest'); d=np.c_[np.interp(s,e,d[:,0]),np.interp(s,e,d[:,1])]
            for a,b,_ in marks: i=(s>=a-1e-3)&(s<=b+1e-3); u=np.array([np.interp(b,L,p[:,k])-np.interp(a,L,p[:,k]) for k in(0,1)]); d[i]=u
            d/=np.linalg.norm(d,axis=1)[:,None]; n=np.c_[d[:,1],-d[:,0]]; at=lambda k:rel.at(*(P+n*np.reshape(k,(-1,1))).T,False); G=at(t/2+1.2); hh=h+sum((dh*np.exp(-(np.hypot(*(P-o-[x,y]).T)/w)**2) for x,y,w,dh in c.get('tall',[])),np.zeros(len(P))); top=np.interp(s,e,gaussian_filter1d(np.interp(e,s,np.maximum(G,at(-t/2-walk*.5)-2.6)+hh),c.get('smooth',7.),mode='nearest')); Q=at(-t/2-walk-bank)
            for a,b,w in marks:   # the walk is level where it meets a tower
                i=(s>=a-1e-3)&(s<=b+1e-3)
                if 'top' in w: top[i]=w['top']
            slim=np.ones(len(P)); [np.minimum(slim,np.clip((np.hypot(*(P-o-[x,y]).T)-r_)/6.,.04,1.),out=slim) for x,y,r_ in c.get('slim',[])]; wide=sum((v*np.exp(-(np.hypot(*(P-o-[x,y]).T)/r_)**4) for x,y,r_,v in c.get('wide',[])),np.zeros(len(P))); Q=at(-t/2-walk-wide-bank*slim); row=lambda i,m,M,z:np.c_[(P[i]-m)@M.T,G[i]-z,top[i]-z,Q[i]-z,n[i]@M.T,slim[i],wide[i]].round(3); shut={round(v,2) for a,b,w in marks if w.get('gap') for v in(a,b)}|({round(v,2) for v in(0.,L[-1])} if not ln.get('open',c.get('open')) else set())
            if ln.get('court'): out.append(court(P,top,ln['court']))
            inner=np.r_[0.,[x for a,b,_ in marks for x in(a,b)],L[-1]]
            for a,b in zip(inner[::2],inner[1::2]):
                k=max(1,int(round((b-a)/seg)))
                if b-a<.6: continue
                for j in range(k):
                    x0,x1=(float(s[np.abs(s-v).argmin()]) for v in(a+(b-a)*j/k,a+(b-a)*(j+1)/k)); i=np.nonzero((s>=x0-.35)&(s<=x1+.35))[0]; i=i[(np.r_[True,np.diff(s[i])>.2])]
                    if len(i)<2 or np.abs(P[i]).max()>R-3: continue
                    m=(P[i[0]]+P[i[-1]])/2; an=float(np.arctan2(*(P[i[-1]]-P[i[0]])[::-1])); M=np.array([[np.cos(an),np.sin(an)],[-np.sin(an),np.cos(an)]]); z=round(float(top[i].mean()),2); rows=row(i,m,M,z); fl=[]
                    for f in fl_:
                        for u in np.arange(np.ceil(s[i[0]]/f['step'])*f['step'],s[i[-1]],f['step']):
                            v=np.array([np.interp(u,s,P[:,0]),np.interp(u,s,P[:,1])])-o
                            if np.hypot(*(v-f['at']))<f['r'] and not fl or fl and fl[-1][0]<u-s[i[0]]-1 and np.hypot(*(v-f['at']))<f['r']: fl.append((round(float(u-s[i[0]]),2),f['cloth'],f.get('sign','red')))
                    args=dict(path=rows.tolist(),t=t,walk=walk,bank=bank,ends=(j==0 and round(a,2) in shut,j==k-1 and round(b,2) in shut),flags=fl,seed=int(abs(m[0])*7+abs(m[1])*3)%9973); out.append(place('curtain','',hwaseong.curtain,args,m,an,z,[np.r_[P[i]+n[i]*(t/2+.4),(P[i]-n[i]*(t/2+walk+bank+wide[i][:,None]))[::-1]]]))
            for a,b,w in marks:   # walk and bank run on behind a tower
                if w.get('gap'): continue
                i=np.nonzero((s>=a-1e-3)&(s<=b+1e-3))[0]; m=(P[i[0]]+P[i[-1]])/2; an=float(np.arctan2(*(P[i[-1]]-P[i[0]])[::-1])); M=np.array([[np.cos(an),np.sin(an)],[-np.sin(an),np.cos(an)]]); z=round(float(top[i].mean()),2)
                if np.abs(P[i]).max()<R-3: out.append(place('curtain','',hwaseong.curtain,dict(path=row(i,m,M,z).tolist(),t=t,walk=walk,bank=bank,face=False),m,an,z,[]))
            for a,b,w in marks:
                i=np.nonzero((s>=a-1e-3)&(s<=b+1e-3))[0]; A,B=P[i[0]],P[i[-1]]; m=(A+B)/2; u=(B-A)/np.linalg.norm(B-A); v=np.array([u[1],-u[0]]); za,zb=float(top[i[0]]),float(top[i[-1]]); z=round((za+zb)/2,2); d=w.get('deep',6.); X=np.linalg.norm(B-A)/2; front=[float(rel.at(*(m+u*x*X+v*y),False)) for x in(-1.1,-.5,0,.5,1.1) for y in(1.,d*.5,d+.8)]; back=[float(rel.at(*(m+u*x*X-v*y),False)) for x in(-1,0,1) for y in(walk,walk+bank)]
                site=dict(w=round(2*X,3),za=round(za-z,3),zb=round(zb-z,3),lo=round(min(front)-z,2),li=round(float(np.mean(back))-z,2)); args=dict(site=site,**w.get('args',{})); an=float(np.arctan2(u[1],u[0])); y0,y1,x_=w.get('ground',[-d-.5,walk,X+.4]); out.append(place(w.get('id') or w['make'],w.get('name',''),hwaseong.MAKE[w['make']],args,m,an,z,[np.array([m+u*x-v*y for x,y in((-x_,y0),(x_,y0),(x_,y1),(-x_,y1))])] if w.get('ground')!=0 else [],r=w.get('r')))
    return out,built
def court(P,top,mat):
    """ground between two walls that run close together and meet at the far end, level with their walks"""
    from scipy.spatial import Delaunay,cKDTree; from shapely.geometry import Polygon,Point
    pg=Polygon(P).buffer(0); pg=max(getattr(pg,'geoms',[pg]),key=lambda g:g.area); x0,y0,x1,y1=pg.bounds; inn=pg.buffer(-1.2); V=np.array([*P,*[(x,y) for x in np.arange(x0,x1,3.) for y in np.arange(y0,y1,3.) if inn.contains(Point(x,y))]]); T_=[t for t in Delaunay(V).simplices if pg.buffer(.05).contains(Point(V[t].mean(0)))]
    d,i=cKDTree(P).query(V,k=6); w=1/(d+.3)**2; h=(top[i]*w).sum(1)/w.sum(1)-.03; c=V.mean(0); z=round(float(h.mean()),2); return place('court','',hwaseong.floor,dict(pts=np.c_[V-c,h-z].round(2).tolist(),tri=[[int(k) for k in t] for t in T_],mat=mat),c,0.,z,[np.array(pg.buffer(.4).exterior.coords)[:-1]])
def place(kind,name,make,args,c,a,z,rings,r=None):
    F,N,parts=make(**args); key=zlib.crc32(repr((kind,args)).encode())&0xffffff; v=np.concatenate([np.concatenate(m.v)[:,:2] for m in F.m.values() if m.v]); w=np.abs(v).max(0)
    return dict(id=f'{kind}-{key:06x}',make='rampart',name=name,foot=None,c=(float(c[0]),float(c[1])),a=a,r=r or float(np.hypot(*w)),far=F,near=N,parts=parts,up=0,z=z,on=None,skip=[],flat=None,rings=rings,keep=1.,cliff=None,shelf=None,plain=[] if name else [round(float(w[0]),1),round(float(w[1]),1),0.])
