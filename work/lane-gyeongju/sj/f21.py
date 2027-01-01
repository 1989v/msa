import sys,os; sys.path[:0]=['.',os.environ['S']+'/sj']; import pc,numpy as np,json; from scipy.optimize import least_squares
K=[(67,335.2,910),(86,344.1,1000),(81.2,354.3,1028),(295.3,298.3,1802),(-10.3,309.3,733),(11.9,332.2,790)]
def res(p):
    r=[(pc.proj(p,[x,y,20])[0][0]-u)/3 for x,y,u in K]
    return np.array(r+[(p[0]-357)/6,(p[1]-192)/6,(p[2]-3.5)/.5,(p[4]-1.)/.5,p[5]/.3,(p[6]-1500)/40])
b=least_squares(res,[357,192,3.5,151,1,0,1500],x_scale=[10,10,1,3,1,1,100]); print(b.x.round(2),res(b.x).round(1)); json.dump(list(b.x),open(pc.S+'/c21.json','w'))
