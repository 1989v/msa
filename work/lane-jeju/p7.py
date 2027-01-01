import os
p=os.path.expandvars('$S/gen_ud.py'); s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)==1,(a[:80],s.count(a)); s=s.replace(a,b)
i=s.index("mt=np.where(f[:,1]<-250,.52"); j=s.index("for _ in range(60):")
s=s[:i]+"""op=np.max([cave(-222,-322,22,.70),cave(-62,-385,34,.74),cave(268,296,12,.5),cave(290,95,14,.5),cave(285,-70,18,.5),cave(300,-285,16,.5),cave(200,-460,16,.5)],0); u_=np.arange(len(f))*st
h0=np.array(rel.at(*(f+n*26).T))-sea; ROCK=16+2.4*np.sin(u_/39.)+1.6*np.sin(u_/17.+1)   # bare rock stands this high over the water, turf leans back above it
mt=np.clip(1-ROCK/np.maximum(h0,1),0,.74); mt=np.where(f[:,1]<-250,mt,np.minimum(mt,np.where(f[:,0]>200,np.interp(f[:,1],[-250,-60,60,260],[.6,.42,.30,.12]),.4))); mt=np.where(op>.2,np.minimum(mt,.97-op),mt); mt=gaussian_filter1d(mt,3)
fo=np.clip(.55*ROCK*np.clip(mt/.2,.4,1)+.62*mt*h0,7,30)+2.*np.sin(u_/47.); fo=gaussian_filter1d(fo,4)
"""+s[j:]
r("bk=18+22*np.clip(hol/12,0,1)","bk=18+26*np.clip(hol/12,0,1)")
r("fo,hol][k].round(1)","fo,hol][k].round(2)"); r("k=slice(None,None,7)","k=slice(None,None,4)")
r("cell=2.6,rows=20,","cell=2.6,rows=25,skirt=.42,arch=op[k].round(2).tolist(),")
r("[band(1,16,-420,400),5200,.26,'broadleaved',9]","[brow,5200,.26,'broadleaved',9]")
r("TUS=[","in_=np.where(hol>1.5,fo+1.5,fo*.66); m_=(f[:,0]>-420)&(f[:,0]<400); brow=np.r_[(f+n*in_[:,None])[m_],(f+n*(fo+15)[:,None])[m_][::-1]].round(1)[::4].tolist()\nTUS=[")
open(p,'w').write(s)
