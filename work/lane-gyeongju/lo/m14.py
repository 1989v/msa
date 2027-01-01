from m12 import *
from scipy.optimize import least_squares
T=lambda u,v:np.array((2467+u/1.5166,1909+v/1.5166)); D3=lambda u,v:np.array((1502+u/2,1188+v/2)); D1=lambda u,v:np.array((1262+u,806+v)); F=dict(t1=T,d3=D3,d1=D1)
def tri(**o):
    f=lambda p:np.concatenate([(proj(CAM[n],np.array([p]),WH[n])[0]-F[n](*q)) for n,q in o.items()]); r=least_squares(f,[110,-130,18]); return r.x.round(2),r.fun.round(1)
if __name__=='__main__':
    for k,o in dict(SE=dict(t1=(215,492),d3=(845,552),d1=(612,333)),SW=dict(t1=(292,350),d3=(517,560),d1=(391,340)),NE=dict(t1=(848,680),d3=(812,378),d1=(578,212)),NW=dict(d3=(530,380),d1=(400,213)),ringW=dict(d3=(545,600),d1=(412,375)),ringE=dict(d3=(817,600),d1=(598,372)),apex=dict(d3=(683,490),d1=(504,289)),apexN=dict(d3=(668,310),d1=(490,165)),deckW=dict(d3=(580,690),d1=(440,430)),deckE=dict(d3=(780,690),d1=(585,430))).items(): print(k,*tri(**o))
