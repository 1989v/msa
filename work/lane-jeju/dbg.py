import sys,os; sys.path.insert(0,os.getcwd()); import place as P
f0=P.fit
def fit(v,w,d,s): print('FIT',v.get('name'),v.get('key'),round(w,1),round(d,1),s,v.get('front'),flush=True); return f0(v,w,d,s)
P.fit=fit
import inspect; src=inspect.getsource(P); i=src.find("    for x in B:\n        b,q,r,t=x['b']"); print(i)
