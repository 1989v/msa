import os
def sub(p,L):
    s=open(p).read()
    for a,b in L: assert s.count(a)==1,(p,s.count(a),a[:80]); s=s.replace(a,b)
    compile(s,p,'exec'); open(p,'w').write(s)
sub('works.py',[("def ribs(S,rel,specs):",'''def merlons(S,rows,zones,gaps=(),every=4.1,h=1.05,t=.72,style=1):
    """battlement on the outer edge of fortress walls drawn without a parapet: blocks under a coping, three loopholes in each, an open slot between two. zones: ground inside the walls; gaps: (x, y, r) kept free for gates"""
    from matplotlib.path import Path
    if 'merlon' not in S.lib:
        m=M(); H.ashlar(m,np.eye(4),-.5,.5,-t/2,t/2,-1.1,h-.14,top='stone'); box(m,(0,0,h-.07),(1.03,t+.16,.14),0,I['slab'])
        for x in(-.31,0,.31): box(m,(x,0,.42 if x else .30),(.062,t+.03,.26),0,I['dark'])
        S.lib['merlon']=('m',m)
    inside=lambda p:any(Path(z).contains_point(p) for z in zones); X=[]; i=0
    while i<len(rows):
        st,hh,th,cr,n=rows[i:i+5]; p=np.cumsum(np.array(rows[i+5:i+5+3*n],float).reshape(-1,3),0)/10; i+=5+3*n
        if st!=style or cr or n<2: continue
        l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1))]; k=max(1,int(round(l[-1]/every))); w=l[-1]/k; at=lambda s:np.array([np.interp(s,l,p[:,j]) for j in range(3)])
        for j in range(k):
            a,b=at(j*w),at((j+1)*w); c=(a+b)/2; d=b[:2]-a[:2]; L=np.linalg.norm(d); d=d/L; o=np.array([d[1],-d[0]]); o=-o if inside(c[:2]+o*3.5) else o; q=c[:2]+o*(th/200-t/2+.02)
            if L>1 and not any(np.hypot(*(q-g[:2]))<g[2] for g in np.asarray(gaps,float)): X.append(T((*q,max(a[2],b[2])*.5+c[2]*.5+hh/10),rz=np.arctan2(d[1],d[0]),s=(L-.34,1,1)))
    S.put('merlon',X)
def ribs(S,rel,specs):''')])
sub('place.py',[("works.ribs(base,rel,local('ribs'));","works.ribs(base,rel,local('ribs')); [works.merlons(base,walls,r['z'],**{**r['merlons'],'gaps':[(x+r['o'][0],y+r['o'][1],q) for x,y,q in r['merlons'].get('gaps',[])]}) for r in RG if r.get('merlons')];")])
s=open('sights.py').read(); i=s.index("def sailboat("); j=s.index("\ndef ",i+5); f=s[i:j]; g=f.replace("def sailboat(l=9.,sail=True):","def sailboat(l=9.,sail=True,cloth='mud'):").replace("face(g,P_,'mud',(1,0,0)); face(g,P_-[.03,0,0],'mud',(-1,0,0))","face(g,P_,cloth,(1,0,0)); face(g,P_-[.03,0,0],cloth,(-1,0,0))").replace('with a brown cloth sail','with a cloth sail'); assert g.count('cloth')>=4; s=s[:i]+g+s[j:]
a="for k,(t,q,w0) in enumerate(((.02,.27,5.2),(.30,.52,5.8),(.56,.80,6.4),(.80,1.,7.4))):"; assert s.count(a)==1; s=s.replace(a,"for k,(t,q,w0) in enumerate(tiers):")
a="every=4.3,cut=None):"; assert s.count(a)==1; s=s.replace(a,"every=4.3,cut=None,tiers=((.02,.27,5.2),(.30,.52,5.8),(.56,.80,6.4),(.80,1.,7.4)),dip=(.02,.12)):")
a="r.uniform(.02,.12))"; assert s.count(a)==1; s=s.replace(a,"r.uniform(*dip))"); compile(s,'sights.py','exec'); open('sights.py','w').write(s)
p=os.path.expandvars('$S/jj_site.py')
sub(p,[("style='fortress',parapet=1.0)","style='fortress',parapet=0),merlons=dict(gaps=[[-10.1,60.8,9.6],[232.9,4.6,9.8]]),yard=YARDS,slab=[[[224,-2],[228,8],[227,18],[222,34],[206,20],[190,15],[176,10],[172,2],[190,-4],[208,-4]]]"),
("args={}),\n dict(id='jj-kimsimin'","args=dict(cloth='plaster')),\n dict(id='jj-kimsimin'"),
("works=[dict(id='jj-uiam'","""def gstair(k,c,turn,w0,base,top,lane,run=9.5):
    # steps up to the gate deck from both sides, along the inner face of the wall
    a=math.radians(turn); o=np.array([math.cos(a),math.sin(a)]); s=np.array([-o[1],o[0]]); return [dict(id=f'jj-{k}{i}',name='',make='stairs',at=np.round(np.array(c)-o*lane+s*e*(w0/2-.1),2).tolist(),turn=turn+90*e,z=top,clear=False,args=dict(w=2.6,h=top-base,run=run)) for i,e in enumerate((-1,1))]
YARDS=[D1,[[-181,-9],[-150,-9],[-148,31],[-181,33]],[[-276,3],[-233,3],[-233,29],[-277,29]],[[-416,-260],[-370,-262],[-368,-224],[-414,-222]],[[-412,-188],[-388,-186],[-388,-156],[-412,-158]]]
works=gstair('gongbuk',(-10.1,60.8),90,18.2,-.75,4.55,3.2)+gstair('chokseokmun',(232.9,4.6),21,18.4,-5.9,-1.15,3.1)+[dict(id='jj-uiam'"""),
("t.new('12683308',[171.2,-42.4],2.2,2.2,-75,1,1,name='의암사적비',roof='pal',steps=0,front='G',back='G',side='G',col=2.3,base=.35,over=1.0,","t.new('12683308',[171.2,-42.4],2.5,2.0,-75,1,1,name='의암사적비',roof='mat',steps=0,front='R',back='O',side='R',col=2.1,base=.5,over=.95,"),
("water=W0),r=78","water=W0,tiers=[[.02,.34,9.5],[.34,.66,11.],[.70,1.,12.]],dip=[.08,.22]),r=78"),
])
