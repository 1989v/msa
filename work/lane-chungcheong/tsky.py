import sys; sys.path.insert(0,'.')
import skyforest as F, time
tests=dict(tower=lambda:F.sky_tower(),span=lambda:F.sky_span(),deck=lambda:F.pond_deck([(-56,28),(-50,22),(-44,16),(-40,10)],(-49,20.5,2.4),-9.,pads=[(-50,5,8,300)],jets=[(-45,20,.5)]),white=lambda:F.MAKE['white_hall'](),rest=lambda:F.MAKE['rest_house'](ring=[(-10.2,30),(-4,-5),(-8,-24),(12,-23),(8,0),(9,41)]),bar=lambda:F.MAKE['snack_bar'](),weirs=lambda:F.rock_weirs(),trees=lambda:F.redwoods([[0,0,0,1],[4,0,0,1],[8,0,0,1]]),places=lambda:F.rest_places([[0,0,0,0]],[[1,1,0]],[[0,0,0],[20,0,0]],[5,5,0,0]),walk=lambda:F.sky_walk([(0,0,10),(10,0,10),(20,5,10),(30,5,10)],[(5,0),(15,0),(25,0)],gate=0.))
for k,f in tests.items():
    if len(sys.argv)>1 and k not in sys.argv[1:]: continue
    t=time.time(); a,b,p=f(); n=[sum(len(q.f) for q in S.m.values()) for S in(a,b)]; print(k,n,[ (l,len(v)) for l,v in b.inst.items()],p,round(time.time()-t,1))
