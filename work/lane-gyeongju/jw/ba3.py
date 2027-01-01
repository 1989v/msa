"""cameras from the skyline of the height model (far hills only) together with the corners of the main hall; then the corners of the cliff from all of them"""
import sys,os,numpy as np,json; sys.path.insert(0,os.environ['S']+'/jw'); import ba; from ba import WH,O,G,proj,axes; import sky; from scipy.optimize import least_squares
SK={'023':[(10,250),(30,254),(60,250),(100,240),(130,238),(145,240),(160,252),(180,248),(200,245),(215,250),(235,262),(250,285),(265,310),(285,330),(300,342),(320,345),(345,343),(370,338),(400,328),(425,318),(450,310),(500,288),(520,280),(540,272),(790,223),(810,221),(840,221),(858,222)],
'040':[(5,103),(20,102),(35,105),(50,117),(65,110),(80,108),(90,110),(105,120),(115,135),(130,150),(150,170),(165,185),(190,196),(210,198),(235,197),(260,190),(300,175),(340,162),(380,147)],
'002':[(10,372),(60,362),(100,352),(150,345),(790,310),(830,313),(870,325),(920,345),(960,338),(1000,326),(1030,338),(1060,350)],
'065':[(5,302),(40,302),(80,301),(120,298),(160,289),(200,275),(250,262),(300,250),(325,247)],
'017':[(5,255),(50,252),(100,248),(150,238),(200,225),(250,212),(280,205)]}
def azel(p,uv,wh):
    F,R,U=axes(*p[3:6]); uv=np.array(uv,float); d=F+(uv[:,:1]-wh[0]/2)/p[6]*R-(uv[:,1:]-wh[1]/2)/p[6]*U; return np.degrees(np.arctan2(d[:,1],d[:,0])),np.degrees(np.arctan2(d[:,2],np.hypot(d[:,0],d[:,1])))
def skyres(p,k):
    az,el=azel(p,SK[k],WH[k]); a,e,_=sky.sky(p[0],p[1],2.,np.sort(az),3500,550); return el-np.interp(az,a,e)
H=dict(BL=(44.9,-6.1,6.35),BR=(54.5,-20.,6.35),BrL=(49.9,-2.75,10.6),BrR=(59.45,-16.65,10.6))
def res(p,k,ws=1.):
    W=WH[k]; r=[(p[2]-2)/.8,p[5]*.7]; r+=list(ws*skyres(p,k)*2)
    for n,u in O[k].items():
        if n in H: r+=list((proj(p,np.array(H[n]),W)-u)/W[0]*200)
    return np.array(r)
if __name__=='__main__':
    for k in SK:
        out=[]
        for f in(.4,.55,.7,.85,1.,1.2):
            for p0 in((35,-35),(5,-45),(20,-40),(-15,-50)):
                yaw=np.degrees(np.arctan2(-9-p0[1],52-p0[0]))+(O[k]['BrL'][0]-WH[k][0]/2)/WH[k][0]/f*50
                try: r=least_squares(res,np.r_[p0,2,yaw,10,0,f*WH[k][0]],args=(k,),x_scale=[10,10,1,10,10,2,200],loss='soft_l1',f_scale=1.5,max_nfev=200)
                except Exception as e: continue
                out.append((r.cost,r.x))
        out.sort(key=lambda t:t[0]); print(k)
        for c,x in out[:1]+[o for o in out if abs(o[1][6]-out[0][1][6])>60][:2]: print('  ',round(c,1),x.round(1),'f/W',round(x[6]/WH[k][0],2),'sky',skyres(x,k).round(1).tolist(),{n:tuple((proj(x,np.array(H[n]),WH[k])-O[k][n]).round().astype(int).tolist()) for n in O[k] if n in H})
