import os; os.environ['CAMS']='~/.cache/msa-diorama/lane-gyeongju/lo/cams2.json'
from m7 import *
t=lambda u,v:(1250+u/1.1,1700+v/1.1); w=lambda u,v:(3900+u,700+v); c=lambda u,v:(1866+u/2,1422+v/2)
def P(uv,z): return lv('t1',uv,z)[:2].round(1).tolist()
print('towers',{k:PT[k].round(1).tolist() for k in('bwi','bei','bwo','beo')})
print('box wall base 42.4',P(w(205,350),42.4),P(w(745,480),42.4)); a,b=P(w(205,350),42.4),P(w(745,480),42.4); print('box wall top',up('t1',w(172,255),a,b),up('t1',w(745,385),a,b),up('t1',w(460,318),a,b))
for z in(46,50,54): print('box roof',z,[P(w(*q),z) for q in((225,170),(390,70),(555,70),(820,180),(745,380),(172,255))])
print('blue roof 36',[P(w(*q),36) for q in((800,275),(1500,425),(1440,695),(760,435))],'42',[P(w(*q),42) for q in((800,275),(1500,425),(1440,695),(760,435))]); print('small vault',[P(w(*q),38) for q in((935,400),(1250,465),(835,400),(1335,510),(880,365),(1290,565))])
# bridge: lower deck
for z in(-2,-1,0,1): print('lower deck',z,'castle end',P(t(305,518),z),P(t(385,452),z),'inner towers',P(t(740,560),z),P(t(825,478),z))
for z in(5,6.5,8): print('upper deck',z,'balcony',P(t(915,500),z),P(t(990,445),z),'mid',P(t(1100,540),z),P(t(1150,470),z),'mouth',P(t(1500,605),z),P(t(1550,490),z))
m1,m2=P(t(1497,565),9),P(t(1553,487),9); print('mouth line',m1,m2)
k=2.2222; L2=lambda u,v:(u,888+v)
A_=np.array([126.5,-150.7]); dr=np.array([103.2,-103.9])-A_; n=np.array([dr[1],-dr[0]])/np.hypot(*dr)
for s in(-6,0,6):
    o=A_-dr/np.hypot(*dr)*s; print('mouth at',s,o.round(1),[up('d3',L2(*q),o,o+n).tolist() for q in((1840,460),(1840,545),(1763,580),(1922,580),(1785,615),(1905,615))])
print('balcony d3',[up('d3',c(*q),PT['bwo'][:2],PT['beo'][:2]).tolist() for q in((30,570),(315,555),(170,605),(170,635),(17,455),(298,440),(298,750))])
print('inner d3',[up('d3',c(*q),PT['bwi'][:2],PT['bei'][:2]).tolist() for q in((168,750),(95,745),(240,745),(168,840),(168,915),(168,985),(110,770),(222,770),(462,720),(462,830))])
