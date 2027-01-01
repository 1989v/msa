import os,re
S=os.environ['S']
def edit(p,rs):
    t=open(p).read()
    for a,b in rs: assert t.count(a)==1,(p,t.count(a),a[:100]); t=t.replace(a,b)
    open(p,'w').write(t)
edit('islegrounds.py',[
 ("l=LineString(P); a=l.buffer(w,single_sided=True) if side>0 else l.buffer(-w,single_sided=True); a=G_(","l=LineString(P); q=Polygon(P).buffer(0) if l.is_ring else None; a=(q.difference(q.buffer(-w,join_style=2)) if (side>0)==l.is_ccw else q.buffer(w,join_style=2).difference(q)) if l.is_ring else l.buffer(w if side>0 else -w,single_sided=True); a=G_("),
 ("lambda P:np.full(len(P),TOP+.07),YARD","lambda P:np.full(len(P),TOP),YARD")])
t=open('lotteworld.py').read(); i=t.index("            g.add(np.array([(0,.1,5.62)"); j=t.index("\n",t.index("            for y in(-1.4,-6.7): g.add(",i))
t=t[:i]+"""            pv=lambda x,y,e=0.:(x,y,6.72-1.55*np.clip(x/l,0,1)+.05*(y+11.5)/11.6+e)       # the paving falls with the street
            lay=lambda x0,x1,y0,y1,e,m:g.add(np.array([pv(x0,y1,e),pv(x0,y0,e),pv(x1,y0,e),pv(x1,y1,e)])@W[:3,:3].T+W[:3,3],[[0,1,2,3]],[[(x0,y1),(x0,y0),(x1,y0),(x1,y1)]],I[m],.5)
            [lay(a,a+l/6,-11.5,.1,0.,'blockpaver') for a in np.arange(6)*l/6]; [lay(x,x+.5,-11.5,.1,.025,'darkpaver') for x in np.arange(1.2,l,5.3)]; [lay(a,a+l/6,y-.5,y,.025,'darkpaver') for y in(-1.4,-6.7) for a in np.arange(6)*l/6]
            for a,b in(((0,.1),(0,-11.5)),((0,-11.5),(l,-11.5)),((l,-11.5),(l,.1))): u,v=np.array(pv(*a)),np.array(pv(*b)); g.add(np.array([u-[0,0,1.2],v-[0,0,1.2],v,u])@W[:3,:3].T+W[:3,3],[[0,1,2,3]],None,I['granite'],.5)"""+t[j:]
open('lotteworld.py','w').write(t)
edit('lotteworld.py',[
 ("for v0,v1,sl in((-7.5,1.5,1),(13.5,21.2,-1),(21.2,29.,1)):","for v0,v1,sl in((-7.5,1.5,1),(13.5,21.2,1),(21.2,29.,1)):"),
 ("m_=np.array([-e_[1],e_[0]])*.13; g.add(np.array([(*a_-m_,24.63),(*b_-m_,24.63),(*b_+m_,24.63),(*a_+m_,24.63)]),[[3,2,1,0]],None,I['cleanwhite'],.5)","line=lambda p,q:g.add(np.array([(*(p-m_),24.63),(*(q-m_),24.63),(*(q+m_),24.63),(*(p+m_),24.63)]),[[3,2,1,0]],None,I['cleanwhite'],.5); m_=np.array([-e_[1],e_[0]])*.13; line(a_,b_); c_=b_-e_*0+ka*3.3*.72+kn*1.5; m_=np.array([-(c_-b_)[1],(c_-b_)[0]])/np.hypot(*(c_-b_))*.11; line(b_,c_)")])
p=S+'/lo/storybook.glsl'; edit(p,[("c*=mix(vec3(1.),vec3(.84,.83,.79),up*.8); gH","c*=mix(vec3(1.),vec3(.84,.83,.79),up*.8); if(v>80.12&&v<80.18) c=mix(c,c*mix(vec3(.66,.72,.70),vec3(1.34,1.24,1.22),R01(n0.x,.30,.70))*mix(1.,.62,R01(n1.y,.70,.84)*R01(n2.x,.45,.62)),up*.55); gH")])
