"""heights and plan of the main building, hotel and theatre in site metres (tower ground = 0)"""
from cam3 import *
def up(pic,uv,a,b):
    """point where the sight line meets the upright plane through plan points a and b"""
    o,d=ray(pic,uv); a,b=np.array(a,float),np.array(b,float); t=b-a; n=np.array([t[1],-t[0]]); s=((a-o[:2])@n)/(d[:2]@n); return (o+d*s).round(2)
def lv(pic,uv,z): o,d=ray(pic,uv); return (o+d*((z-o[2])/d[2])).round(2)
def two(**uv):
    A=np.zeros((3,3)); b=np.zeros(3)
    for k,q in uv.items(): o,d=ray(k,q); M=np.eye(3)-np.outer(d,d); A+=M; b+=M@o
    x=np.linalg.solve(A,b); return x.round(2),[round(float(np.linalg.norm((np.eye(3)-np.outer(*[ray(k,q)[1]]*2))@(x-ray(k,q)[0]))),2) for k,q in uv.items()]
L=lambda u,v:(u,888+v); R=lambda u,v:(740*2.2222+u/1.4,480*2.2222+v/1.4)
if __name__=='__main__':
    a,b=(-67.3,-48.6),(80.7,-2.8)
    for u,v in((540,60),(800,58),(1200,56),(1600,56),(1960,60)): print('crown',up('d3',L(u,v),a,b))
    n=np.array([.296,-.955])*31.2; a1,b1=np.array(a)+n,np.array(b)+n
    for u,v in((490,200),(700,203),(960,200),(1700,194),(1965,190)): print('rim',up('d3',L(u,v),a1,b1), lv('d3',L(u,v),41.9), lv('d3',L(u,v),40.5))
    for nm,(u,v) in dict(E=(370,246),D=(810,252),C=(1255,256),B=(1703,262),A=(2066,257)).items(): print('corner',nm,lv('d3',L(u,v),41.93),PT[nm].round(1))
    for nm,(u,v) in dict(winTop=(1312,330),ornT=(1312,292),ornB=(1312,315),band=(1300,572),winL=(1295,330),winR=(1329,330),oL=(1282,292),oR=(1342,292),oBL=(1292,315),oBR=(1332,315)).items(): print(nm,up('d3',L(u,v),(58.6,-114.4),(98.4,-101.5)))
    for nm,(u,v) in dict(tubeL=(1762,580),tubeR=(1922,580),tubeTop=(1840,455)).items(): print(nm,up('d3',L(u,v),(99.6,-105),(130.3,-95.5)))
