"""both.py files... : keep both sides of every conflict. In parts.json a comma joins the sides"""
import re,sys,json

def pairs(q):
    names=[k for k,_ in q]
    if len(set(names))!=len(names): raise SystemExit('same key twice: '+', '.join(sorted({n for n in names if names.count(n)>1})))
    return dict(q)

for p in sys.argv[1:]:
    t=open(p).read()
    def f(m):
        a,b=m[1],m[2]
        if p.endswith('.json') and a.strip():
            a=a.rstrip(); a=(a if a.endswith(',') else a+',')+'\n'
        return a+b
    t=re.sub(r'<<<<<<< [^\n]*\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n',f,t,flags=re.S)
    if p.endswith('.json'): print(p[-20:],len(json.loads(t,object_pairs_hook=pairs)))
    open(p,'w').write(t)
