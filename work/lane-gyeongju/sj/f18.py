import sys,os; sys.path[:0]=['.',os.environ['S']+'/sj']; import pc,numpy as np,json,land; from scipy.optimize import least_squares
s=json.load(open('../../public/dioramas/tours/tour-126080.json')); o=s['origin']; hz=land.Relief(o['lat'],o['lon'],450.); print('z0',hz.z0); Z=lambda x,y:max(float(hz.at(x,y))+hz.z0,1.)
def dist(p,L):
    L=np.array(L,float); a,b=L[:-1],L[1:]; t=np.clip(((p-a)*(b-a)).sum(1)/((b-a)**2).sum(1),0,1); q=a+(b-a)*t[:,None]; return np.hypot(*(p-q).T).min()
LN=[([(5,295),(66,321),(145,359),(216,400),(296,438)],[(441,650),(455,560),(430,745)]),
([(-38,343),(-51,319),(-69,291),(-78,279),(-131,214),(-151,187),(-193,111)],[(300,985),(480,1160),(640,1290)]),
([(-225,79),(-184,141),(-137,220),(-117,248),(-104,271)],[(100,1115),(330,1265),(450,1345),(570,1430)]),
([(-190,79),(-93,149),(55,244),(94,260),(165,282),(216,292),(256,293)],[(800,645),(900,735),(1230,860),(1440,965)])]
PT=[(447.1,93.8,12.,1386,None),(361.1,132.4,1.5,1293,534),(0,306,5,318,765),(350,341,5,820,None)]
hzp=[(860,387),(1100,383),(1500,376),(1900,372)]
def res(p,full=False):
    r=[]
    for L,P in LN:
        for u,v in P:
            z=5.
            for _ in range(3): g=pc.ground(p,u,v,z); z=Z(*g) if abs(g).max()<440 else 5.
            d=np.hypot(*(g-p[:2])); r.append(dist(g,L)/max(d,20)*p[6]/3)
    for x,y,z,u,v in PT: q=pc.proj(p,[x,y,z])[0]; r+=[(q[0]-u)/3]+([(q[1]-v)/3] if v else [])
    for u,v in hzp: d=pc.ray(p,u,v); r.append((d[2]+np.sqrt(2*max(p[2],1)/6.371e6*.87))*p[6])
    return np.array(r+[(p[6]-1442)/25,(p[0]+207)/12,(p[1]-186)/12])
best=min((least_squares(res,[-207+a,186+b,58,8,-13,-1,1442],x_scale=[10,10,5,3,3,1,100],loss='soft_l1',f_scale=4) for a in(-15,10) for b in(-15,10)),key=lambda r:r.cost); print(best.x.round(2),round(best.cost,1)); print(res(best.x).round(1)); json.dump(list(best.x),open(pc.S+'/c18.json','w'))
