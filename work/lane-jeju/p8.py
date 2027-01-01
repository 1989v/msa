import os
def sub(f,*R):
    s=open(f).read()
    for a,b in R: assert s.count(a)==1,(f,a[:90],s.count(a)); s=s.replace(a,b)
    open(f,'w').write(s)
sub('sights.py',("reach=np.full(n,3.)+np.maximum(a[:,5],0),","reach=np.full(n,3.)+np.maximum(a[:,5],0)+(0 if arch is None else 30.*np.clip(op*6,0,1)),"))
sub(os.path.expandvars('$S/gen_ud.py'),
 ("cave(300,-285,16,.5),cave(200,-460,16,.5)],0); u_","cave(300,-285,16,.5)],0); u_"),
 (",cave(200,-460,16,5)],0)","],0)"),
 (".55*ROCK*np.clip(mt/.2,.4,1)+.62*mt*h0,7,30)",".9*ROCK*np.clip(mt/.2,.5,1)+.55*mt*h0,8,32)"),
 ("bk=18+26*np.clip(hol/12,0,1)","bk=18+20*np.clip(hol/12,0,1)"),
 ("skirt=.42,","skirt=.5,"),
 ("rough=1.5,bed=1.7,dip=.035,mat='basalt'","rough=1.5,bed=1.9,dip=.035,mat='tuff'"),
 ("reefs=dict(cell=2.4,mat='basalt')","reefs=dict(cell=2.4,mat='tuff')"))
