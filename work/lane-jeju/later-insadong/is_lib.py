"""Insadong-gil: the line of the street, the outlines beside it and where along it they stand"""
import json,os,numpy as np
S_=os.path.expanduser('~/.cache/msa-diorama/lane-jeju'); D=json.load(open(os.path.expanduser('~/IdeaProjects/msa-diorama-jeju/portal-fe/public/dioramas/tours/tour-264353.json')))
road=np.array(next(p['line'] for p in D['paths'] if p['osm']=='way/26658460'),float).reshape(-1,2)*[1,-1]; cum=np.r_[0,np.cumsum(np.hypot(*np.diff(road,axis=0).T))]
def along(p):
    b=None
    for i in range(len(road)-1):
        a,c=road[i],road[i+1]; t=np.clip((p-a)@(c-a)/((c-a)@(c-a)),0,1); e=a+(c-a)*t; d=float(np.hypot(*(p-e)))
        if b is None or d<b[0]: b=(d,cum[i]+t*(cum[i+1]-cum[i]),float(np.sign((c-a)[0]*(p-a)[1]-(c-a)[1]*(p-a)[0])))
    return b   # distance, metres from the north end, 1 = east side (left hand going south)
def at(s,off=0.): i=min(max(np.searchsorted(cum,s)-1,0),len(road)-2); d=road[i+1]-road[i]; L=np.hypot(*d); return road[i]+d*(s-cum[i])/L+np.array([-d[1],d[0]])/L*off
B={b['osm']:np.array(b['ring'],float).reshape(-1,2)*[1,-1] for b in D['buildings']}; N={b['osm']:b for b in D['buildings']}
def rows(reach=14.):
    R=[]
    for o,q in B.items():
        q=q[:-1] if np.allclose(q[0],q[-1]) else q; E=[]
        for i in range(len(q)):
            a,c=q[i],q[(i+1)%len(q)]; L=np.hypot(*(c-a))
            if L<1.5: continue
            m=along((a+c)/2); u=along(a); v=along(c); t=at(min(m[1]+.5,cum[-1]))-at(max(m[1]-.5,0)); par=abs((c-a)@t)/L/np.hypot(*t)
            if m[0]<reach and par>.75: E.append((m[0],i,round(min(u[1],v[1]),1),round(max(u[1],v[1]),1),round(float(L),1),m[2]))
        if E: d=min(e[0] for e in E); E=[e for e in E if e[0]<d+2.5]; R.append(dict(osm=o,side='E' if E[0][5]>0 else 'W',s0=min(e[2] for e in E),s1=max(e[3] for e in E),d=round(d,1),edges=[e[1] for e in E],h=N[o].get('height'),lv=N[o].get('levels'),name=N[o].get('name'),area=round(float(abs(np.cross(q,np.roll(q,-1,0)).sum()/2)))))
    return sorted(R,key=lambda r:(r['side'],r['s0']))
if __name__=='__main__':
    for r in rows(): print(r['side'],r['s0'],r['s1'],'d',r['d'],r['osm'],'n',len(B[r['osm']])-1,'e',r['edges'],'A',r['area'],r['h'] or '',r['lv'] or '',r['name'] or '')
