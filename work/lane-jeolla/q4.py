import hanok as H,place as PL,parts as P,json,numpy as np
P.bracket_textures()
S=dict(w=6.9,d=6.6,nx=3,ny=3,roof='moim',col=2.9,stone_col=1.0,over=2.0,upper=dict(w=3.,d=2.9,nx=1,ny=1,roof='moim',col=1.25,over=1.75))
for t in H.build(PL.spec_hall(S)).tiers: print(t.kind,round(t.z0,2),round(t.zc1,2),'eave',round(t.ye,2),round(float(H.surf(t,*H.dims(t,0)[2:],0,0)),2))
import works
o=works.banks
def b(S_,rel,cuts,earth=False,rubble=()):
    print('earth',earth,len(rubble))
    for q,hs,dp,lv,dry in cuts: q=np.asarray(q); print(q.min(0).round(),q.max(0).round(),lv if not callable(lv) else 'fn',dp,len(q),q[np.abs(q[:,0]-92.2)<.3][:4].tolist())
    raise SystemExit
works.banks=b; PL.main('tour-125555')
