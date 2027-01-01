"""halls that the map leaves out, as rectangles seen in several photographs. A hall: cx, cy, turn of the front, half eaves width, half eaves depth, height of the eaves corner, height of the ridge, half ridge"""
import sys,os,json,numpy as np; sys.path.insert(0,os.environ['S']+'/jw'); from ba3 import axes,proj; import sky; from cams import P,PH,skyres; from scipy.optimize import least_squares
D=json.load(open(os.environ['S']+'/jw/ba.json')); C0={**D['cam'],**json.load(open(os.environ['S']+'/jw/cams.json'))}; WH={k:tuple(v) for k,v in D['wh'].items()}; WH.update({k:v[0] for k,v in PH.items()}); WH.update({'061':(940,627),'007':(720,500)})
dem=lambda x,y:float(sky.r.raw(np.array([x]),np.array([y]))[0]-sky.z0)
def corner(h,n):
    cx,cy,th,w,d,e,r,l=h; t=np.radians(th); f=np.array([np.cos(t),np.sin(t)]); x=np.array([-f[1],f[0]]); c=np.array([cx,cy]); s=dict(L=-1,R=1)[n[-1]]   # left as one stands in front looking at it: local -x
    if n[:2]=='ef': q=c+x*w*s+f*d; z=e
    elif n[:2]=='eb': q=c+x*w*s-f*d; z=e
    else: q=c+x*l*s; z=r
    return np.r_[q,z]
def solve(halls,cams,obs,free=(),show=True):
    """halls: name -> (first guess, tolerance); cams: name -> (guess, tolerance); obs: photo -> [(hall, corner, (u,v))]"""
    H=list(halls); K=list(cams); nh=len(H)*8
    def res(v):
        r=[]
        for i,h in enumerate(H): g,t=halls[h]; r+=list((v[8*i:8*i+8]-np.array(g))/np.array(t))
        for j,k in enumerate(K):
            p=v[nh+7*j:][:7]; g,t=cams[k]; r+=list((p-np.array(g))/np.array(t)); W=WH[k]
            for h,n,u in obs.get(k,[]): q=corner(v[8*H.index(h):][:8],n) if h in H else P[n]; r+=list((proj(p,q,W)-u)/W[0]*400)
            if k in PH and k in C0:
                for a,u in PH[k][1].items():
                    if a in P: r+=list((proj(p,P[a],W)-u)/W[0]*600)
        return np.array(r)
    v=np.concatenate([np.array(halls[h][0],float) for h in H]+[np.array(cams[k][0],float) for k in K]); xs=np.concatenate([np.array(halls[h][1],float) for h in H]+[np.array(cams[k][1],float) for k in K]); r=least_squares(res,v,x_scale=np.maximum(xs,1e-3),loss='soft_l1',f_scale=2,max_nfev=2000); v=r.x
    if show:
        print('cost',round(r.cost,1)); [print(h,v[8*i:8*i+8].round(2).tolist()) for i,h in enumerate(H)]
        for j,k in enumerate(K): p=v[nh+7*j:][:7]; print(k,p.round(1),'f/W',round(p[6]/WH[k][0],2),[(h,n,tuple((proj(p,corner(v[8*H.index(h):][:8],n) if h in H else P[n],WH[k])-u).round().astype(int).tolist())) for h,n,u in obs.get(k,[])])
    return {h:v[8*i:8*i+8].tolist() for i,h in enumerate(H)},{k:v[nh+7*j:][:7].tolist() for j,k in enumerate(K)}
