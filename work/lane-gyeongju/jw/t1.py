import sys,os; sys.path.insert(0,os.environ['S']+'/jw'); from ba import *
def one(k,names,free=True):
    best=None; W=WH[k]; n0=len(HK)
    def f(v):
        h=dict(zip(HK,v[:n0])); P=pts(h,np.zeros((13,3))); p=v[n0:]; r=[(h[a]-H0[a])/SG[a]*2 for a in HK]+[(p[2]-2)/.8*2,p[5]*1.5,(p[6]/W[0]-.95)/.4]
        for n in names: r+=list((proj(p,np.array(P[n]),W)-O[k][n])/W[0]*1000)
        return np.array(r)
    for x in range(-40,60,15):
        for y in range(-80,0,15):
            for fk in(.7,1.1):
                yaw=np.degrees(np.arctan2(-5-y,58-x)); r=least_squares(f,np.r_[list(H0.values()),x,y,2,yaw,5,0,W[0]*fk],x_scale=np.r_[np.ones(n0),10,10,1,10,10,2,300],loss='soft_l1',f_scale=5,max_nfev=200)
                if best is None or r.cost<best.cost: best=r
    v=best.x; h=dict(zip(HK,v[:n0].round(2))); P=pts(h,np.zeros((13,3))); print(k,names,'cost',round(best.cost,1),'cam',v[n0:].round(1)); print('  ',{a:float(h[a]) for a in('heb','hrb','hek','hrk','s','px','py')},{n:tuple((proj(v[n0:],np.array(P[n]),W)-O[k][n]).round().astype(int).tolist()) for n in names})
one('065',['BL','BR','BrL','BrR']); one('017',['BL','BR','BrL','BrR']); one('002',['BL','BR','BrL','BrR'])
one('065',['BL','BR','BrL','BrR','KL','KR','KrL']); one('017',['BL','BR','BrL','BrR','KL','KR','KrL','PT','PB']); one('023',['KL','KrL','KrR','BL','BrL','YR','YrR'])
