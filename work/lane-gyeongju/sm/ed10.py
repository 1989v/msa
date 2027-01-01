# applied once: racks with body, three rails to the eave, round the corner; the shared shop front as it was unless asked
f='seomun.py'; s=open(f).read()
def sub(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
sub("def front(g,W,L,low,fine,r,awn=.6,signs=True,unit=3.6):","def front(g,W,L,low,fine,r,awn=.6,signs=True,unit=3.6,day=False):")
sub('a name board over each and here and there an awning"""\n    n=max(1,int(round(L/unit)))','a name board over each and here and there an awning. day: under a white roof the back wall shows and the awnings are navy"""\n    n=max(1,int(round(L/unit)))')
sub("pane(g,W,x-w/2+.16,x+w/2-.16,.1,low-.4,'arcwall',y=.005); bx(","day and pane(g,W,x-w/2+.16,x+w/2-.16,.1,low-.4,'arcwall',y=.005); bx(")
sub("m=('postred','boomyellow','awnnavy','postgreen','rosecloth','cleanwhite','awnnavy','discream')[int(k.integers(8))]","m=('postred','boomyellow','tarpblue','postgreen','rosecloth','cleanwhite','tarpblue','discream')[int(k.integers(8))]; m='awnnavy' if day and m=='tarpblue' else m")
sub("if f: front(g,W,L,low,fine,r)","if f: front(g,W,L,low,fine,r,day=True)")
sub("front(g,W,L,3.3,fine,np.random.default_rng(i+40),awn=.5)","front(g,W,L,3.3,fine,np.random.default_rng(i+40),awn=.5,day=True)")
sub("if L>5: front(g,W,L,3.6,fine,r,awn=.5)","if L>5: front(g,W,L,3.6,fine,r,awn=.5,day=True)")
# --- stands along the lot
i=s.index("    if k in'cC':\n"); j=s.index("    elif k=='b':\n",i); b=s[i:j]
c=b[:b.index("        if k=='C':")].replace("if k in'cC':","if k=='c':").replace("CLOTH[v%4 if k=='c' else (0,2,0,1)[v%4]]","CLOTH[v%4]")
s=s[:i]+c+"    elif k=='C': rack(m,[(-1.3,.05,0.),(1.3,.05,0.)],v,fine,r)\n    elif k=='K': rack(m,[(.78*np.sin(a),.98-.78*np.cos(a),a) for a in np.radians((-45,-22,0,22,45))],0,fine,r,True)\n"+s[j:]
new='''RACK=(('navy','postdark','blackmetal','slateviolet','navy','olivedrab','hullskin','umberboard','camopaint','postdark'),('discream','rosecloth','awnnavy','blushpaint','postdark','leafred','skycloth','cleanwhite','navy','discream'),('navy','camopaint','postdark','blackmetal','umberboard','olivedrab','navy','hullskin','indigocloth','drumgrey'),('maroon','umberboard','leafred','postdark','slateviolet','rosecloth','hullskin','navy','discream','blackmetal'))
def worn(m,at,z,h,mat,r,w=.46,fine=1):
    """coat on a hanger seen from the front, with folds down the cloth and sleeves beside it. at: place and frame on the rail"""
    s=w/2; t=r.random(); u=np.array([-1,-.5,0,.5,1.]) if fine else np.array([-1,0,1.]); F=r.uniform(.03,.11,(2,len(u))); F[:,0]=F[:,-1]=.01; F[1]+=.03
    P=[at(x*s*.90,-.05-.03*(1-abs(x)),z-.03-.09*abs(x)**1.5) for x in u]+[at(x*s*(.92+.10*q),-.05-F[q][i],z-(h*.42 if q==0 else h)) for q in(0,1) for i,x in enumerate(u)]; n=len(u)
    m.add(A_(P),[[q*n+i+n,q*n+i+n+1,q*n+i+1,q*n+i] for q in(0,1) for i in range(n-1)],None,I[mat],t)
    for e in((-1,1) if fine else ()): V=[at(e*s*.88,-.05,z-.10),at(e*s*1.02,-.13,z-h*.40),at(e*s*1.24,-.05,z-h*.40),at(e*s*.96,-.14,z-h*.84),at(e*s*1.20,-.06,z-h*.84)]; m.add(A_(V),[g if e>0 else g[::-1] for g in([0,1,2],[1,3,4,2])],None,I[mat],t)
    if fine and r.random()<.45: m.add(A_([at(0,-.095,z-.26),at(s*.24,-.075,z-.045),at(-s*.24,-.075,z-.045)]),[[0,1,2]],None,I['drumgrey' if mat!='drumgrey' else 'postdark'],t)
def packed(m,at,x0,x1,z,h,cols,r,pitch,d=.22,stripe=False):
    """clothes close together on a rail, each seen from its edge: a fold that stands out towards the viewer, higher at the hook and sloping over the shoulder"""
    n=max(2,int(round((x1-x0)/pitch))); w=(x1-x0)/n; c=cols[int(r.integers(len(cols)))]
    for i in range(n):
        if stripe or r.random()<.72: c=cols[(i%2) if stripe else int(r.integers(len(cols)))]
        x=x0+w*(i+.5); e=r.uniform(-.3,.3)*w; q=r.uniform(.8,1.12); b=h*r.uniform(.88,1.03)
        m.add(A_([at(x,-.01,z),at(x+e*.5,-d*q,z-.13*(d>.15)),at(x+e,-d*q*1.1,z-b),at(x-w*.52,0,z-.05),at(x-w*.52,-.01,z-b),at(x+w*.52,0,z-.05),at(x+w*.52,-.01,z-b)]),[[3,4,2,1],[3,1,0],[1,2,6,5],[1,5,0]],None,I[c],r.random())
def rack(m,path,v,fine,r,corner=False):
    """wall of clothes with its front at -Y: three rails one over the other up to the eave, and a trolley of folded ones in front with a price on paper over its edge. path: points of the rail with the heading of its front; over a corner the rail and the trolley bend"""
    P=np.array(path,float); D=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]; L=D[-1]; C=RACK[v%4]
    def at(x,y,z): i=min(max(int(np.searchsorted(D,x))-1,0),len(D)-2); t=(x-D[i])/(D[i+1]-D[i]); p=P[i]*(1-t)+P[i+1]*t; a=p[2]; return (p[0]-y*np.sin(a),p[1]+y*np.cos(a),z)
    for z in(2.86,2.04,1.24): [rod(m,at(a,0,z),at(b,0,z),.016 if fine else .025,'zincsteel',4 if fine else 3) for a,b in zip(D[:-1],D[1:])]
    [rod(m,at(x,.03,0),at(x,.03,2.9),.018,'zincsteel',3) for x in((.02,L-.02) if fine and not corner else ())]
    m.add(A_([at(x,.12,z) for z in(.1,2.95) for x in D]),[[i,i+1,len(D)+i+1,len(D)+i] for i in range(len(D)-1)],None,I['blackstone'],.5)
    face=v%4 in(0,3) or corner; n=max(3,int(round(L/(.27 if fine else .5))))
    if face:
        for i in range(n): worn(m,lambda x,y,z,o=L*(i+.5)/n,y0=-.05*(i%2):at(min(max(o+x,0),L),y+y0,z),2.84-r.uniform(0,.03),r.uniform(.72,.82),'limepaint' if corner and i==n//2 else C[int(r.integers(10))],r,.46 if fine else .56,fine)
    else: packed(m,at,0,L,2.84,.80,C,r,.088 if fine else .32)
    packed(m,at,0,L,2.02,.79,C,r,.080 if fine else .32); packed(m,at,0,L,1.22,.66,(C[1],C[7]) if v%4==1 else C,r,.056 if fine else .32,.12,stripe=v%4==1)
    k=len(D)-1 if corner else 1; X=np.linspace(0,L,k+1); G=[D[i]/L*(L) for i in range(len(D))] if corner else X
    for z,a,b,mt in((.60,-.28,-.90,'drumgrey'),(.16,-.34,-.84,'zincsteel')):
        V=[at(x,y,z) for y in(b,a) for x in G]; m.add(A_(V),[[i,i+1,k+1+i+1,k+1+i] for i in range(k)],None,I[mt],.5); m.add(A_([at(x,b,z-q) for q in(.05,0) for x in G]),[[i,i+1,k+1+i+1,k+1+i] for i in range(k)],None,I[mt],.5)
    m.add(A_([at(x,-.40,q) for q in(0,.56) for x in G]),[[i,i+1,k+1+i+1,k+1+i] for i in range(k)],None,I['blackstone'],.5)
    [rod(m,at(x,y,0),at(x,y,.60),.016,'zincsteel',3) for x in((.04,L-.04) if fine else ()) for y in(-.86,)]
    def slab(x,w,y0,y1,z,h,mat,t):
        V=A_([at(x+a*w,y,q) for q,i in((z,1.),(z+h,.90)) for a,y in((-.5*i,y0),(.5*i,y0),(.5*i,y1),(-.5*i,y1))]); m.add(V,[[0,1,5,4],[1,2,6,5],[3,0,4,7],[4,5,6,7]],None,I[mat],t)
    n=max(3,int(round(L/(.29 if fine else .7))))
    for i in range(n):
        x=L*(i+.5)/n; w=L/n*.94; z=.60; c=C[int(r.integers(10))]
        for _ in range(int(r.integers(2,5)) if fine else 1): h=r.uniform(.045,.085)*(1 if fine else 3); slab(x+r.uniform(-.01,.01),w*r.uniform(.88,1),-.90+r.uniform(0,.04),-.36,z,h,c if r.random()<.6 else C[int(r.integers(10))],r.random()); z+=h
        if fine and r.random()<.62: q=r.uniform(.15,.34); slab(x,w*.96,-.82,-.42,.17,q,('postdark','umberboard','rosecloth','ochrepanel','hullskin','drumgrey')[int(r.integers(6))],r.random())
    for x in(np.arange(.24,L-.1,.44 if not corner else .40) if fine else np.arange(.45,L,.9)):
        x+=r.uniform(-.05,.05); w,h=r.uniform(.11,.145),r.uniform(.20,.30); q=r.uniform(-.02,.02); V=[at(x-w,-.935,.62-h+q),at(x+w,-.935,.62-h-q),at(x+w,-.915,.63),at(x-w,-.915,.63)]; m.add(A_(V),[[0,1,2,3]],None,I['cleanwhite'],r.random())
        if fine: [m.add(A_([at(x-w*.7,-.945,z),at(x-w*.7+e,-.945,z),at(x-w*.7+e,-.94,z+.022),at(x-w*.7,-.94,z+.022)]),[[0,1,2,3]],None,I['postdark'],.5) for z,e in((.55,w*r.uniform(.8,1.4)),(.49,w*r.uniform(.6,1.3)),(.44,w*r.uniform(.5,1.2))) if z>.64-h]
'''
i=s.index("def stall(k,v,fine):"); s=s[:i]+new+s[i:]
# --- the tubes hang in front of the clothes
sub("beam(g,put_(W,(-shelf*.5,-shelf*.5,low-.06)),put_(W,(L+shelf*.5,-shelf*.5,low-.06)),.07,.05,'arcsteel')","beam(g,put_(W,(-shelf*.8,-shelf*.8,low)),put_(W,(L+shelf*.8,-shelf*.8,low)),.07,.05,'arcsteel')")
sub("bx(g,(x,-shelf*.5,low-.10),(1.25,.09,.045),'ledline',W)","bx(g,(x,-shelf*.8,low-.04),(1.25,.09,.045),'ledline',W)")
open(f,'w').write(s)
