import os
def sub(f,*R):
    s=open(f).read()
    for a,b in R: assert s.count(a)==1,(f,a[:90],s.count(a)); s=s.replace(a,b)
    open(f,'w').write(s)
F='../../src/pages/place/tour3d/diorama/'
sub('works.py',
 ("rail=0,rails='pine',ease=2.):","rail=0,rails='pine',ease=2.,boards=0.,square=0.):"),
 ('with a railing on both sides"""\n    from sights import run,slab,parapet,rod\n','with a railing on both sides. boards: width of the planks laid across it, square: thickness of squared posts that carry three flat rails"""\n    from sights import run,slab,parapet,rod,beam\n'),
 ("    g.add(np.array(V),F,None,I[mat],.5)\n    for k in(-1,1):\n        E=C+N*k*(w/2-.05); parapet(g,E,rail,rails,1,(1.,.55),.05,3);",
  """    if boards:   # planks with an open joint between them over a dark underside
        V=np.array(V); V[:,2]-=.05; r=np.random.default_rng(7); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C[:,:2],axis=0),axis=1))]; at=lambda u,k:np.array([np.interp(u,L,(C+N*w/2*k)[:,i]) for i in range(3)])
        for u in np.arange(0,L[-1]-boards/2,boards): v=min(u+boards-.016,L[-1]); q=[at(u,1.),at(u,-1.),at(v,-1.),at(v,1.)]; g.add(np.array(q+[p-[0,0,.05] for p in(q[0],q[1])]),[[0,1,2,3],[4,5,1,0]],[[(0,0),(w,0),(w,boards),(0,boards)]]*2,I[mat],r.random())
    g.add(np.array(V),F,None,I['dark' if boards else mat],.5)
    for k in(-1,1):
        E=C+N*k*(w/2-.05)
        if square:
            W=np.eye(4); [beam(g,frame((0,0,0),(*d[i,:2],0),(-d[i,1],d[i,0],0),(0,0,1)),np.linalg.solve(frame((0,0,0),(*d[i,:2],0),(-d[i,1],d[i,0],0),(0,0,1)),[*(p-UP*.3),1])[:3],np.linalg.solve(frame((0,0,0),(*d[i,:2],0),(-d[i,1],d[i,0],0),(0,0,1)),[*(p+UP*(rail+.12)),1])[:3],square,rails) for i,p in enumerate(E)]
            for z_ in(rail-.02,rail*.66,rail*.34): t=square*.32; grid(g,np.stack([E+N*t+[0,0,z_-.06],E+N*t+[0,0,z_+.06],E-N*t+[0,0,z_+.06],E-N*t+[0,0,z_-.06],E+N*t+[0,0,z_-.06]],1),I[rails],smooth=False,flip=False)
        else: parapet(g,E,rail,rails,1,(1.,.55),.05,3)
        """))
s=open('works.py').read(); s=s.replace("        else: parapet(g,E,rail,rails,1,(1.,.55),.05,3)\n         q=np.stack(","        else: parapet(g,E,rail,rails,1,(1.,.55),.05,3)\n        q=np.stack("); open('works.py','w').write(s)
sub('land.py',
 ("def elders(S,rel,spots):\n    \"\"\"old spreading trees that stand among the planted ones: [x, y, height, turn]\"\"\"","def elders(S,rel,spots,light=False):\n    \"\"\"old spreading trees that stand among the planted ones: [x, y, height, turn]. light: fewer limbs and sprays, for trees seen from farther off\"\"\""),
 ("(10.,13.,3.4,3,3))):\n        P_=spots[v::3]","(10.,13.,3.4,3,3))):\n        P_=spots[v::3]; k_='grove' if light else 'elder'"),
 ("S.lib[f'elder{v}{nm}']=('m',M())\n        old_tree(S.lib[f'elder{v}wood'][1],S.lib[f'elder{v}crown'][1],h,w,girth,stems,limbs,seed=50+v,cards=42,size=.46,n=9,burl=3); q=","S.lib[f'{k_}{v}{nm}']=('m',M())\n        old_tree(S.lib[f'{k_}{v}wood'][1],S.lib[f'{k_}{v}crown'][1],h,w,girth*(.8 if light else 1),*((2,2) if light and stems>1 else (1,4) if light else (stems,limbs)),seed=(60 if light else 50)+v,**(dict(cards=21,size=.66,n=6,rings=5) if light else dict(cards=44,size=.42,n=9,burl=3))); q="),
 ("[S.put(f'elder{v}{nm}',q) for nm in('wood','crown')]","[S.put(f'{k_}{v}{nm}',q) for nm in('wood','crown')]"))
sub('place.py',("    land.elders(base,rel,sp['elders']) if sp.get('elders') else None\n","    land.elders(base,rel,sp['elders']) if sp.get('elders') else None\n    land.elders(base,rel,sp['grove'],True) if sp.get('grove') else None\n"))
sub(F+'surface.glsl.ts',("L(vec3(182.,166.,140.)),R01(k.x,.46,.70)*.75); c=mix(c,L(vec3(92.,72.,56.))","L(vec3(188.,179.,160.)),R01(k.x,.46,.70)*.75); c=mix(c,L(vec3(94.,84.,72.))"))
sub(F+'palette.ts',("oldbark: [146, 130, 110], frond: [68, 88, 48]","oldbark: [150, 142, 126], frond: [62, 78, 46]"))
