import sys,os; sys.path.insert(0,os.environ['S']+'/sj'); import pc,numpy as np,itertools
K={'pav':(447.1,93.8,None,1386,487),'cafe':(361.1,132.4,1.5,1293,534),'mintL':(62.2,345.5,None,303,450),'mintM':(67,335.2,None,346,480),'mintR':(86,344.1,None,390,480),'brR':(15.7,317.9,None,366,690),'brL':(-14.5,311.3,None,190,600),'glass':(350,341,None,820,500),'gR':(40.2,325.2,None,372,560)}
hz=[(860,387),(1100,383),(1500,376),(1900,372)]; pri=[(0,-207,9),(1,186,9),(6,1442,25)]
for S_ in(['pav','mintL','mintM','mintR'],['pav','glass','mintR','mintM'],['pav','brR','brL'],['pav','mintL','mintM','mintR','brR','glass']):
    x,r=pc.fit([K[k] for k in S_],[-205,185,55,15,-12,0,1450],hz,pri=pri); print(S_,x.round(1),r.round(1)); print({k:(pc.proj(x,[*K[k][:2],K[k][2] or 30])[0].round(0).tolist(),K[k][3:]) for k in K})
