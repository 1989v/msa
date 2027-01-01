"""as ba.py, but only the main hall is taken from the map: the places of the other hall, the pagoda and the cliff corners are free"""
import sys,os,numpy as np,json; sys.path.insert(0,os.environ['S']+'/jw'); import ba; from ba import WH,O,G,proj,axes; from scipy.optimize import least_squares
F={'KL':((57.9,14.4,5.2),(8,8,1.)),'KR':((61.4,2.8,5.2),(8,8,1.)),'KrL':((62.5,13.5,7.8),(8,8,1.2)),'KrR':((64.6,6.1,7.8),(8,8,1.2)),'PT':((42.5,-19.4,5.),(6,6,.6)),'PB':((42.5,-19.4,.3),(6,6,.2)),'YR':((15.8,-3.5,4.4),(5,5,.8)),'YrR':((11.2,2.8,7.4),(5,5,1.)),'KcL':((59.5,11.,1.4),(8,8,.5)),'KcR':((62,2.,1.4),(8,8,.5))}
for k in G: F[k]=((340,420,110),(200,200,80))
FN=list(F); O={k:dict(v) for k,v in O.items()}
for k in list(O): 
    if k in sys.argv[1:]: O.pop(k)
K=list(O); C0={'064':(44,4,2,15,8,0,700),'065':(37,-35,2,57,12.7,0,523),'017':(41,-27,2,60,9.5,2.6,478),'040':(30,-40,2,50,5,0,500),'002':(11,-41,2,56,16,1.5,874),'023':(-5,-40,2,45,8,0,700)}
def pts(v): P=dict(BL=(44.9,-6.1,v[0]),BR=(54.5,-20.,v[0]),BrL=(49.9,-2.75,v[1]),BrR=(59.45,-16.65,v[1])); P.update({n:v[2+3*i:5+3*i] for i,n in enumerate(FN)}); return P
NP=2+3*len(FN)
def res(v):
    P=pts(v); r=[(v[0]-6.35)/.3*2,(v[1]-10.6)/.4*2]+[(v[2+3*i+j]-F[n][0][j])/F[n][1][j] for i,n in enumerate(FN) for j in range(3)]; r+=[(P['PT'][0]-P['PB'][0])/.1,(P['PT'][1]-P['PB'][1])/.1]
    for i,k in enumerate(K):
        p=v[NP+7*i:][:7]; W=WH[k]; r+=[(p[2]-2.)/.8*2,p[5]*1.,(p[6]/W[0]-.8)/.3]
        for n,u in O[k].items(): r+=list((proj(p,np.array(P[n]),W)-u)/W[0]*1000*(.5 if n in('YR','PB') else 1))
    return np.array(r)
v=np.r_[6.35,10.6,np.array([F[n][0] for n in FN]).ravel(),np.concatenate([C0[k] for k in K])]
xs=np.r_[1,1,np.array([F[n][1] for n in FN]).ravel(),np.tile([10,10,1,10,10,2,300],len(K))]
for fs in(40,10,4): r=least_squares(res,v,x_scale=xs,loss='soft_l1',f_scale=fs,max_nfev=3000); v=r.x
if __name__=='__main__':
    P=pts(v); print('cost',round(r.cost,1),'bogwang',v[:2].round(2)); [print(n,np.round(P[n],1),round(float(np.hypot(P[n][0]-30,P[n][1]+30)))) for n in FN]
    for i,k in enumerate(K): p=v[NP+7*i:][:7]; print(k,p.round(1),{n:tuple((proj(p,np.array(P[n]),WH[k])-u).round().astype(int).tolist()) for n,u in O[k].items() if np.abs(proj(p,np.array(P[n]),WH[k])-u).max()>2.5})
    json.dump(dict(P={n:np.array(q,float).tolist() for n,q in P.items()},cam={k:v[NP+7*i:][:7].tolist() for i,k in enumerate(K)},wh=WH),open(os.environ['S']+'/jw/ba.json','w'))
