import sys,runpy,numpy as np; sys.path.insert(0,'.'); import works
b=works.banks
def pr(S,rel,cuts,*a,**k):
    G=np.array([193.3,-251.1]); u=np.array([.622,-.783]); n=np.array([.783,.622])
    for q,hs,dp,lv,dry in cuts: print('CUT',np.round(q,1).tolist()[:4],dp,lv,dry)
    for P in(80,84,88,95,104,113,120,125): print('REL',P,[round(float(rel.at(*(G-P*u+s*n))),2) for s in(-14,-11,-10.2,-6,-1.9,0,1.9,6,10.2,11,14)])
    print('G',float(rel.at(*G)),'O',float(rel.at(147.1,-214.7))); raise SystemExit
works.banks=pr; sys.argv=['place.py',sys.argv[1]]; runpy.run_path('place.py',run_name='__main__')
