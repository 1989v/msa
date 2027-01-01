import sys; sys.path.insert(0,'.'); import numpy as np, folk as K, hanok as H
TOW=dict(levels=[dict(w=11.9,d=11.9,nx=5,ny=5,along=(1.9,2.7,2.7,2.7,1.9),across=(1.9,2.7,2.7,2.7,1.9),over=2.15),dict(w=9.8,d=9.8,nx=5,ny=5,along=(1.3,2.4,2.4,2.4,1.3),across=(1.3,2.4,2.4,2.4,1.3),over=2.4),dict(w=7.35,d=7.35,nx=3,ny=3,over=2.2),dict(w=5.25,d=5.25,nx=3,ny=3,along=(1.35,2.55,1.35),across=(1.35,2.55,1.35),over=2.2),dict(w=3.3,d=3.3,nx=1,ny=1,over=2.35,between=True,roof='moim',wall='plain')],eaves=(3.9,6.9,9.9,12.8,15.8),top=17.6,tip=3.6)
EAST=dict(levels=[dict(w=16.9,d=14.9,nx=5,ny=4,along=(2.6,3.9,3.9,3.9,2.6),across=(2.6,4.85,4.85,2.6),over=3.3),dict(w=14.,d=12.,nx=5,ny=4,along=(1.2,3.87,3.86,3.87,1.2),across=(1.2,4.8,4.8,1.2),over=2.94,wall='slat'),dict(w=10.7,d=8.7,nx=3,ny=2,over=2.87,wall='slat',roof='pal')],eaves=(5.3,9.7,14.1),top=18.,steps=2,between=True,drop=.35,squat=.8)
WEST=dict(levels=[dict(w=27.5,d=17.9,nx=7,ny=5,over=2.9,wall='plain'),dict(w=25.1,d=15.5,nx=7,ny=5,over=2.9,wall='plain',roof='pal')],eaves=(3.9,6.9),top=13.2,steps=2,between=True,drop=.35,squat=.8)
import parts as P0; P0.bracket_textures()
if __name__=='__main__':
    tri=lambda S:sum(len(f)-2 for m in S.m.values() for f in m.f)
    for n,k in dict(tower=TOW,east=EAST,west=WEST).items():
        kk={a:b for a,b in k.items() if a not in('levels','eaves','top','tip')}
        for t in K.storeys(k['levels'],k['eaves'],**kk): print(n,'z0 %.2f col %.2f zc0 %.2f zp %.2f zb %.2f pur %.2f ye %.2f'%(t.z0,t.h.col,t.zc0,t.zp,t.zb,t.pur,t.ye))
        F,N,P=K.highhall(**k); print(n,'far',tri(F),'near',tri(N),{a:len(np.concatenate(b)) for a,b in N.inst.items()}, [p[0] for p in P]); print(max(float(np.concatenate(m.v)[:,2].max()) for m in N.m.values()))
    F,N,P=K.terraces(); print('terr',tri(F),tri(N),{a:len(np.concatenate(b)) for a,b in N.inst.items()})
    F,N,P=K.westwing(sign='국립민속박물관'); print('west',tri(F),tri(N))
