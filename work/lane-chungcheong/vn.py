# vn.py <palette file> : names by kind 24 variant 34..45
import re,sys; s=open(sys.argv[1]).read(); T=[]
for b in re.split(r'\n(?=export const|const )',s): T.append(b)
K={};Va={}
for b in T:
    d=dict((a,float(x)) for a,x in re.findall(r"(\w+): (-?[\d.]+)(?=[,\s}])",b))
    if re.match(r'(export )?const KIND',b): K.update(d)
    if re.match(r'(export )?const VARIANT',b): Va.update(d)
D={}
for n,k in K.items():
    if k==24 and Va.get(n,0)>=33: D.setdefault(Va[n],[]).append(n)
for v in sorted(D): print(v,D[v])
