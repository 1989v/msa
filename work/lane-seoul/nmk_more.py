# further photographs solved against the finished frame, and a measuring tool
from nmk_all import *
V=np.load(PD); u,C=un(V[:nv]); DR=dict(zip(kd,V[nv:])); q=pts(u); Wd=dict(W)
def fit(P,wh,g,pr=None,ring=()):
    P=[(np.array(a,float),np.array(b,float)) for a,b in P]
    def r(c):
        o=[(proj(c,[a],wh)[0]-b)/3 for a,b in P if len(a)==3]+[np.array([c[5]/.02,(c[6]-g[6])/.15])]
        if pr: o.append(np.array([(c[2]-pr[0])/pr[1]]))
        for nm,rr,zz,s,p in ring:
            Q=circ(DR['cx'],DR['cy'],DR[rr],DR[zz],c,wh,DR['e']); j=np.argmax(s*Q[:,0]); o.append((Q[j]-np.array(p))*[1,.4]/3)
        return np.concatenate(o)
    best=None; R=np.random.default_rng(2)
    for i in range(25):
        x=np.array(g,float); 
        if i: x+=R.normal(size=7)*[8,8,.3,.2,.05,0,.08]
        s=least_squares(r,x,loss='soft_l1',x_scale='jac')
        if best is None or s.cost<best.cost: best=s
    c=best.x; print(round(best.cost,1),np.round(c[:6],3),'map',glob(c[:2]).round(1),'f',round(float(np.exp(c[6]))),[tuple((proj(c,[a],wh)[0]-b).round().astype(int).tolist()) for a,b in P]); return c
lg=np.log; H,ho,th=u['H'],u['ho'],u['th']
C['e']=fit([(q['L'],(348,458)),(q['J'],(773,262)),(q['at'],(845,428)),(q['a0'],(852,1140)),((u['xa'],th,ho),(893,441))],(1920,1440),[35,-40,1.6,-.75,.25,0,lg(1700)],(1.6,.15)); Wd['e']=(1920,1440)
C['x']=fit([(q['L'],(313,200)),(q['at'],(557,292)),(q['bt'],(840,328)),((DR['cx']+DR['rs'],DR['cy'],DR['zs']),(846,275))],(1024,768),[-45,-95,-3,.45,.1,0,lg(1100)],(-3,1.5)); Wd['x']=(1024,768)
C['o']=fit([(q['bt'],(1079,344)),(q['w0'],(1168,402)),(q['w1'],(1224,407)),(q['g0'],(1428,373)),(q['g1'],(1452,374)),(q['f0'],(1577,371)),(q['f1'],(1698,390)),(q['R'],(1817,407))],(1920,1078),[-25,-115,-3,.9,.05,0,lg(1290)],(-3,2)); Wd['o']=(1920,1078)
C['m']=fit([(q['at'],(141,571*1920/1920)),(q['bt'],(1700,620))],(1920,1440),[20,-60,0,.1,.1,0,lg(1700)],(0,1)) if 0 else None
C['y']=fit([(q['bt'],(845,600)),(q['b0'],(845,1090)),((u['xb'],th,ho),(803,596)),((DR['cx']-0,-0,0),(0,0))][:3],(1920,1277),[18,32,1.6,2.2,.12,0,lg(1300)],(1.6,.15),[('rim','rm','zm',1,(538,590)),('ring','rr','zr',1,(531,885))]); Wd['y']=(1920,1277)
def at(n,px,x=None,y=None,z=None):
    c=C[n]; d=ray(c,px,Wd[n]); k=(z-c[2])/d[2] if z is not None else (y-c[1])/d[1] if y is not None else (x-c[0])/d[0]; return (np.array(c[:3])+d*k).round(2)
def two(a,pa,b,pb):
    A,B=np.array(C[a][:3]),np.array(C[b][:3]); da,db=ray(C[a],pa,Wd[a]),ray(C[b],pb,Wd[b]); M_=np.stack([da,-db],1); s=np.linalg.lstsq(M_,B-A,rcond=None)[0]; P,Q=A+da*s[0],B+db*s[1]; return ((P+Q)/2).round(2),round(float(np.linalg.norm(P-Q)),2)
