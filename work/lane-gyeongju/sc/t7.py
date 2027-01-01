import sys,os; S=os.environ['S']; sys.path[:0]=[S+'/sc',S]; from ov import *
for n,uv,zs in(('shadow',(200,1545),(12,13,14)),('gantry post r',(410,1605),(12,13,14)),('sign gantry r post?',(250,1420),(13,18,20)),('road r kerb under deck',(735,1292),(13,14)),('P1 shadow head',(3000,1300),(16,20))): print(n,[(z,at_z(p,uv,z,WH).round(1)[:2].tolist()) for z in zs])
# height over the upright line through a mapped foot
def up(q,uv0,uv1): 
    a=proj(p,(*q,0.),WH)[0]; b=proj(p,(*q,30.),WH)[0]; return [round(float(30*(v-a[1])/(b[1]-a[1])),1) for v in(uv0[1],uv1[1])]
g=at_z(p,(410,1605),13,WH)[:2]; print('pole',up(g,(410,1605),(405,1375)))
print('car at yard len',[at_z(p,uv,11.9,WH).round(2)[:2].tolist() for uv in((2605,1625),(2745,1588))])
print('abut',[proj(p,(-259.3,-460.1,z),WH).round().tolist() for z in(12,14,20,25)])
