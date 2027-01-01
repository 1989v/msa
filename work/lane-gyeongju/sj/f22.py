import sys,os; sys.path[:0]=['.',os.environ['S']+'/sj']; import pc,numpy as np,json; from scipy.optimize import least_squares
K=[((62.2,345.5),1412,None),((86,344.1),1447,None),((-14.5,311.3),1358,None),((15.7,317.9),1426,None),((37.5,272.9),1551,546),((51.3,260.8),1601,543),((-93.4,227.6),1556,738),((-88,219.7),1612,722),((-81,292),1271,640),((-74,285.8),1318,637),((361.1,132.4),1884,467),((447,93.8),1930,None),((295.3,298.3),1657,None),((-33.3,317.7),1303,578),((-13.5,311.2),1372,572),((-184,141),None,None)]
def pan(p,q,z):
    d=np.array(q)-p[:2]; r=np.hypot(*d); b=np.arctan2(d[1],d[0]); return (p[3]-b)*p[4], p[5]+p[6]*(p[3]-b)+p[4]*p[7]*(p[2]-z)/r, r
def res(p):
    r=[]
    for q,u,v in K:
        a=pan(p,q,4.8 if v!=467 else 1.5)
        if u: r.append((a[0]-u)/4)
        if v: r.append((a[1]-v)/4)
    for u,v in((1850,400),(2400,402),(2950,404)): r.append((p[5]+p[6]*u/p[4]-v)/2)
    return np.array(r+[(p[0]+199)/5,(p[1]-193)/5,(p[2]-56.5)/3,(p[7]-1)/.05])
b=least_squares(res,[-199,193,56.5,2.6,620,400,0,1],x_scale=[10,10,5,.1,50,10,5,.1]); print(b.x.round(3)); print(res(b.x).round(1)); json.dump(list(b.x),open(pc.S+'/c22.json','w')); p=b.x
print('bearing at 0, 3840',np.degrees([p[3],p[3]-3840/p[4]]).round(1))
