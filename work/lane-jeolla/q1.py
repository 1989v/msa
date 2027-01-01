import hanok as H,place as PL,json,os,numpy as np,sys,parts as P
P.bracket_textures()
S=dict(w=20.6,d=7.4,nx=5,ny=2,along=[3.6,4.0,5.4,4.0,3.6],roof='woo',steps=2,between=True,col=2.3,base=.25,over=3.3,drop=.5,squat=.85,lift=1.2,upper=dict(w=19.,d=5.8,nx=5,ny=2,along=[2.8,4.0,5.4,4.0,2.8],roof='woo',steps=2,between=True,col=1.8,over=3.4,drop=.2,squat=.88,lift=1.2))
h=PL.spec_hall(S); 
for t in H.build(h).tiers: print(t.kind,round(t.z0,2),round(t.zc1,2),'eave',round(t.ye,2),round(float(H.surf(t,*H.dims(t,0)[2:],0,0)),2))
g=dict(w=10.8,d=5.4,nx=3,ny=2,roof='pal',col=2.6,over=1.95,base=.25); t=H.build(PL.spec_hall(g)).tiers[0]; print(t.zc1,t.ye)
x=json.load(open(os.environ['DIORAMA_OSMX']+'/tour-125555.json'))
for l in x['lines']:
    q=np.array(l['line'],float)
    if l['kind']!='city_wall' and np.hypot(*(q-[551,655]).T).min()<60: print(l['kind'],l['osm'],q.round(1).tolist())
W={l['osm']:np.array(l['line'],float) for l in x['lines']}
C=W['way/477619512']; i=np.hypot(*(C-[-427,-589]).T).argmin(); print('sw',i,C[i-4:i+5].round(1).tolist()); print(C[68:74].round(1).tolist()); print(C[10:20].round(1).tolist()); print('yongdo',C[94:134].round(0).tolist())
E_=W['way/477630804']; print(E_[78:84].round(1).tolist(),E_[108:126].round(1).tolist()); D=W['way/477729484']; print(D[8:24].round(1).tolist())
sys.path.insert(0,os.environ['S']); import hz
for n,p in dict(dn=(252.8,-445.4),sb=(-742,208),hy=(-395,-777),ne=(679.6,758.6),bh=(119,574),hh1=(62,577),hh2=(94,575)).items(): print(n,hz.wall(*p,5))
