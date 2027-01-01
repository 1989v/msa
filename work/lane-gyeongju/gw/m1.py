import sys,os; sys.path.insert(0,os.environ['S']+'/gw'); from ray import *
W=np.array([-11.5,-14.3]); e=np.array([.888,.460]); s=np.array([.46,-.888]); uv=lambda P:np.round([(P[:2]-W)@e,(P[:2]-W)@s,P[2]],2)
B={'088':dict(ridgeN=(466,918),eaveR=(556,1020),footL=(280,1100),boxNE=(205,1008),boxNEb=(228,1115),winL=(420,1028),winLb=(420,1040)),'092':dict(ridgeN=(583,810),eaveR=(653,886),footL=(432,948),boxNE=(379,874),boxNEb=(396,957)),'086':dict(ridgeN=(490,878),eaveR=(545,935),footL=(395,985),boxNE=(350,930),boxNEb=(368,990))}
for ph,d in B.items():
    for n,q in d.items(): print(ph,n,uv(wall(ph,q,W,s)))
    print()
R={'088':(460,820),'092':(577,731),'086':(465,832)}
nS=W+s*12.3
for ph,q in R.items(): print(ph,'ridgeS on front plane',uv(wall(ph,q,nS,s)))
for ph,q in {'088':[(222,908),(398,900)],'092':[(388,797),(525,795)]}.items(): [print(ph,'box roof S edge',uv(wall(ph,a,W+s*11.2,s))) for a in q]
