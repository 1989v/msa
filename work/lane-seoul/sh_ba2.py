import io,contextlib,numpy as np
with contextlib.redirect_stdout(io.StringIO()): exec(open('sh_ba.py').read().split('best=None')[0])
v0=np.load('sh_ba.npy'); zj=lambda X,Y:(740+X/3,630+Y/3); al=lambda X,Y:(330+X/2,740+Y/2)
JJ=[(u(-18,14.5),zj(585,137)),(u(-12,14.5),zj(733,137)),(u(-6,14.5),zj(880,137)),(u(0,14.5),zj(1033,138)),(u(6,14.5),zj(1188,139)),(u(12,14.5),zj(1345,140)),(u(18,14.5),zj(1505,141)),(e(-18,0),zj(557,533)),(e(-12,0),zj(718,533)),(e(-18,7.4),zj(557,345)),(e(12,7.4),zj(1378,355))]
SH=dict(RL=dict(A=(488,753),J=al(1040,436)),RR=dict(A=(1040,754),J=al(1395,447)),SL=dict(A=(470,1020),J=al(1090,650)),SR=dict(A=(1270,1000),J=al(1255,660)),P=dict(A=(183,305),B=(1118,357),J=(803.5,901)),Q=dict(A=(185,382),B=(1118,411)),
 W1=dict(B=(849,781),J=al(665,648)),W2=dict(B=(422,802),J=al(483,692)),W3=dict(B=(416,900),J=al(388,810)),W4=dict(B=(907,943),J=al(455,855)))
K=list(SH); dims=dict(A=(1600,1067),B=(1920,1080),J=(1800,1200)); x0=dict(RL=(48.5,44.5,-1.2),RR=(48.5,58.8,-1.2),SL=(64,49,-2.5),SR=(64,54.7,-2.5),P=(56,42.5,6.4),Q=(56,42.5,4.8),W1=(65,34,-2),W2=(68,29,-2),W3=(75,29,-2.3),W4=(77,32,-2.5))
def res(v,full=False):
    C=dict(A=v[0:6],B=v[6:12],J=v[12:18]); X={k:v[18+3*i:21+3*i] for i,k in enumerate(K)}; R=[]
    for n,L in(('A',AA),('B',BB),('J',JJ)): R.append((proj(C[n],np.array([x for x,_ in L],float),*dims[n])-np.array([q for _,q in L],float)).ravel())
    for k in K:
        for n,q in SH[k].items(): R.append((proj(C[n],X[k][None],*dims[n])-np.array([q])).ravel())
    g=lambda a,s:np.atleast_1d(a)/s*3
    R+=[g(X['RL'][2]-X['RR'][2],.1),g(X['SL'][2]-X['SR'][2],.08),g(X['RL'][0]-X['RR'][0],.4),g(X['SL'][0]-X['SR'][0],.25),g(X['P'][:2]-X['Q'][:2],.05),g(X['P'][2]-X['Q'][2]-1.58,.1),g(X['RL'][2]+1.3,.8)]
    return np.concatenate(R) if not full else R
best=None
for z in(0,-3,3):
    s=np.r_[v0[:18],*[x0[k] for k in K]]; s[14]+=z; r=least_squares(res,s,loss='soft_l1',f_scale=4,max_nfev=6000)
    if best is None or r.cost<best.cost: best=r
v=best.x; print('cost',round(best.cost,1)); [print(n,v[i:i+3].round(2),np.degrees(v[i+3]).round(1),np.degrees(v[i+4]).round(1),v[i+5].round()) for n,i in(('A',0),('B',6),('J',12))]; [print(k,v[18+3*i:21+3*i].round(2)) for i,k in enumerate(K)]
R=res(v,True); print([np.abs(x).round(0).astype(int).tolist() for x in R]); np.save('sh_ba2.npy',v)
pa,pb,pj=v[:6],v[6:12],v[12:18]
out=[job('plaza',pa,(1600,1067),'1:13'),job('lawn',pb,(1920,1080),'1:13'),job('air',pj,(1800,1200),'1:13')]; open('sh_jobs.txt','w').write(' '.join(out)); print(out)
