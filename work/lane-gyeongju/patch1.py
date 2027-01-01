import re,os
p='sights.py'; s=open(p).read()
i=s.index('def riverwall('); j=s.index('def flatrock('); body=s[i:j]
def bs(a,b):
    global body; assert body.count(a)==1,(body.count(a),a[:80]); body=body.replace(a,b)
bs('door=None,water=0.,share=.6,seed=5,every=4.3):','door=None,water=0.,share=.6,seed=5,every=4.3,cut=None):')
bs('door: x of a postern with a stair down to the rocks"""','door: x of a postern with a stair down to the rocks; cut: line in front of which the terrain is lowered, longer than the rocks because the step fades out over 40 m at both ends"""')
bs('''; brow=np.c_[X,m-1.2]
    S,_,_=scarp(brow,np.full(12,water-.4),y_(rock,np.linspace(X[0],X[-1],40)),'joint',1.2,seed,3.,.35); g=S.g('b')
''','''; S=H.Scene(); g=S.g('b')
    v=np.linspace(0,1,9)[:,None]; w_=gaussian_filter(r.normal(size=(9,len(X))),(.8,1.4)); face(g,np.stack([np.broadcast_to(X,(9,len(X))),a+.5+(m-a+.4)*v+w_*.8,water-1.2+(zr-water+1.1)*v**.72+w_*.5],2),'cliff',(0,-1.,.6))
    def block(c,w,d,h,rz,dip):   # one joint block: squared plan, worn edges, bedding planes that dip along the bank
        e=np.linspace(0,2*np.pi,21); f=lambda q:np.sign(q)*np.abs(q)**.5; j=gaussian_filter1d(r.normal(size=(7,21)),1.2,axis=1,mode='wrap')*.055; j[:,-1]=j[:,0]; W=T(c,rz=rz)@T((0,0,0),ry=dip)
        P_=np.stack([np.c_[f(np.cos(e))*w/2*(k+j[i]),f(np.sin(e))*d/2*(k+j[i]),np.full(21,z*h)+j[(i+3)%7]*h*(.5 if z>.5 else 0)] for i,(k,z) in enumerate(((1.02,-.5),(1.04,.2),(.97,.52),(1.0,.56),(.96,.88),(.80,1.),(0,1.03)))]); P_=P_@W[:3,:3].T+W[:3,3]; face(g,P_,'cliff',away(P_,(*c[:2],c[2]-h*.2)))
    for k,(t,q,w0) in enumerate(((.02,.26,3.4),(.30,.50,3.9),(.56,.78,4.2),(.80,1.,4.8))):
        x=X[0]+r.uniform(0,2)
        while x<X[-1]:
            w=w0*r.uniform(.62,1.3); A,B_,z=np.interp(x,X,a),np.interp(x,X,m),np.interp(x,X,zr)-water; hh=z*(.40 if k<3 else .52)
            if z>1.6*k: block((x,A+(B_-A)*t+1.2+r.normal()*.45,water+z*q-hh+(-.25 if k==3 else r.normal()*.25)),w*1.10,min((B_-A)*.42+1.,5.2),hh,r.normal()*.10+np.arctan2(np.interp(x+1,X,a)-np.interp(x-1,X,a),2)*.7,r.uniform(.02,.12))
            x+=w
    for _ in range(int((X[-1]-X[0])/2.2)): x=r.uniform(X[0],X[-1]); w=r.uniform(.7,2.); block((x,np.interp(x,X,a)-r.uniform(-.4,1.0),water-.3),w,w*r.uniform(.6,1),w*r.uniform(.35,.7)+.3,r.random()*3,0)
''')
k0=body.index('    for _ in range(int(L[-1]*2.6)):'); k1=body.index('    return S,None,[]',k0); body=body[:k0]+body[k1:]
s=s[:i]+body+s[j:]
l=open('land.py').read()
def ls(a,b):
    global l; assert l.count(a)==1,(l.count(a),a[:80]); l=l.replace(a,b)
ls("trees_lib(S,bool(len(bamboo))); r=","trees_lib(S,bool(len(bamboo)) or any(t[2]=='bamboo' for t in singles)); r=")
ls("3.5 if t[2]=='needleleaved' else 2.5","3.5 if t[2]=='needleleaved' else 4.5 if t[2]=='bamboo' else 2.5")
ls("z=edge_z(rel,R,X[:,0],X[:,1])-.15; sc=","z=edge_z(rel,R,X[:,0],X[:,1])-.15; put={(t[0],t[1]):t[4] for t in singles if len(t)>4}; z=np.array([put.get((a,b),c) for a,b,c in zip(X[:,0],X[:,1],z)]); sc=")
m=open('landmarks.py').read(); a="shelf=(np.array(a['path'],float)[:,:2]+[x,y],*l['shelf'])"; assert m.count(a)==1; m=m.replace(a,"shelf=(np.array(a.get('cut') or a['path'],float)[:,:2]+[x,y],*l['shelf'])")
q=os.path.expandvars('$S/jj_site.py'); t=open(q).read()
def ts(a,b):
    global t; assert t.count(a)==1,(t.count(a),a[:60]); t=t.replace(a,b)
ts("def lm(e,x,y):","""TOP=[(95,3),(170,3),(182,1.9),(194,1.4),(207,-.4),(219,-1.0),(232,-1.8),(241,-2)]; FOOT=[(95,-1.4),(110,-1.2),(133,-.9),(160,-1.0),(170,-1.6),(182,-2.8),(194,-3.4),(207,-4.9),(219,-5.6),(232,-6.4),(241,-6.8)]; ROCK=[(92,-11.4),(105,-10.4),(118,-9),(126,-6.4),(135,-4.9),(152,-4.3),(165,-5.6),(178,-7),(190,-8.4),(205,-10),(220,-11.2),(241,-12)]
import numpy as np
ip=lambda L,x:float(np.interp(x,[p[0] for p in L],[p[1] for p in L])); rn=np.random.default_rng(12); brush=[]
def cover(x0,x1,n,kind,size,v0=.12,v1=.95):
    for x in rn.uniform(x0,x1,n):
        v=rn.uniform(v0,v1); a_,b_=ip(toe+on,x),ip(wl,x); m_=a_+(b_-a_)*.6
        if abs(x-151)<2.2 or (abs(x-171.2)<3.4 and v<.62): continue
        y=m_+(b_-m_)*v if v>=0 else m_+(m_-a_)*v; z=ip(ROCK,x)+(ip(FOOT,x)-ip(ROCK,x))*max(v,0)**.85+(0 if v>=0 else (ip(ROCK,x)-W0)*v); brush.append([round(float(x),2),round(y,2),kind,round(float(size*rn.uniform(.75,1.25)),3),round(z-.35,2)])
cover(93,126,46,'bamboo',.42,-.75,.9); cover(93,132,34,'broadleaved',.34,-.7,.9); cover(126,150,40,'broadleaved',.24); cover(153,205,150,'bamboo',.19,.25,.95); cover(153,238,60,'broadleaved',.23,.1,.95)
CUT=[(56,-42)]+[(x,y-13) for x,y in wl[1:12]]+[(208,-34),(222,-30.5),(240,-28),(276,-30)]
def lm(e,x,y):""")
i0=t.index("save('진주성'"); i1=t.index("A=[150.,-45.]"); sv=t[i0:i1]; t=t[:i0]+t[i1:]
i2=t.index("E_=[lm("); t=t[:i2]+sv+t[i2:]
ts("save('진주성','jinjuseong',dict(name='진주성',origin=O,","save('진주성','jinjuseong',dict(name='진주성',origin=O,zones=[[[150,-62],[204,-62],[204,-30],[190,-30],[166,-38],[150,-46]]],trees=brush,")
t,n=re.subn(r"top=rel\(\[.*?\]\),foot=rel\(\[.*?\]\),rock=rel\(\[.*?\]\)","top=rel(TOP),foot=rel(FOOT),rock=rel(ROCK),cut=R2(CUT)",t); assert n==1; ts("shelf=[30.,0,True,13.]","shelf=[30.,0,True,12.]")
ts("2.2,2.0),z=-5.6","2.4,2.2),z=-5.1"); ts("over=2.5,stair=0,flat=False","over=3.0,stair=0,flat=False"); ts("[232,5,15,-3.4]","[232,5,24,-3.4]")
ts("nx=3,ny=2,name='공북문',two=True,roof='pal',steps=2,orn=3,col=3.2,base=.3,over=2.3,","nx=3,ny=2,name='공북문',roof='pal',steps=2,orn=3,col=3.0,base=.3,over=2.3,upper=dict(w=11.0,d=3.8,nx=3,ny=2,roof='pal',steps=2,col=1.7,over=2.2,front='N',back='N',side='N',orn=3),")
compile(t,q,'exec'); compile(s,p,'exec'); open(p,'w').write(s); open('land.py','w').write(l); open('landmarks.py','w').write(m); open(q,'w').write(t); print('patched')
