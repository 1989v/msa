"""all four pictures at once, the south-west one with its lens centre free; the theatre's roof corners tie it to the picture from the tower"""
import copy; from cam2 import *
c=lambda u,v:(1866+u/2,1422+v/2); k=5200/2340; R_=lambda u,v:(740*2.2222+u/1.4,480*2.2222+v/1.4); T=lambda u,v:(2450+u/.9,2280+v/.9)
S=copy.deepcopy(S); K=dict(K); TW=(421.73,137.88); K.update(tw1=(*TW,'tw1'),tw2=(*TW,'tw2')); G=dict(G,tw1=(200,90),tw2=(60,60))
S['d3']=dict(top=c(957,88),east=c(1103,230),west=c(855,362),look=c(729,478),grif=c(1162,668),tall=c(1240,752),octa=c(1283,932),lant=c(1415,888),bwi=c(168,585),bei=c(462,560),bwo=c(17,308),beo=c(298,288),A=(2066,1147,.4),B=(1703,1150,.4),C=(1255,1144,.4),D=(810,1140,.4),E=(370,1134,.4),tw1=(2094*k,300*k,.5),tw2=(2089*k,550*k,.5),
  ch1=R_(1115,88),ch2=R_(1412,85),ch3=(*R_(1300,30),.6),ch4=(*R_(1030,40),.6),ch5=(*R_(1912,190),.5),ch6=(*R_(1978,312),.5),ch7=(*R_(828,83),.5))
S['t1'].update(ch1=T(308,272),ch2=T(233,425),ch3=T(683,565),ch4=T(750,410),ch5=(*T(172,815),.5),ch6=(*T(118,885),.5),ch7=(*T(390,172),.5))
GU.update(ch1=(160,-90,38),ch2=(185,-85,38),ch3=(190,-45,38),ch4=(165,-50,38),ch5=(215,-70,28),ch6=(220,-68,20),ch7=(145,-95,35))
guess=lambda n:np.array(GU.get(n,(185,-268,22)),float); C['d3']=[230,-530,74,97,-3,0,4700]; WH['d3']=(5200,3485); FP['d3']=(4160,250); POS=dict(t1=((408,128,490),(7,7,8)))
if __name__=='__main__':
    import json; c_,p_,g_=run(K,G,S,C,WH,guess,dict(FP,d1=(6035,150)),shift=('d1','d3'),pos=POS)
    for n in('ch1','ch2','ch3','ch4','ch5','ch6','ch7','top','bwo','beo','bwi','bei'): print(n,p_[n].round(1),end='; ')
    json.dump(dict(c={q:v.tolist() for q,v in c_.items()},p={q:np.asarray(v).tolist() for q,v in p_.items()},g=g_),open('~/.cache/msa-diorama/lane-gyeongju/lo/cams2.json','w'))
