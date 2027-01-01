import subprocess,re,sys
def mats(r):
    s=subprocess.run(['git','show',f'{r}:portal-fe/scripts/diorama/parts.py'],capture_output=True,text=True).stdout
    out=[]
    for m in re.finditer(r'^MATS(\+?)=(\[.*?\])[ \t]*(#.*)?$',s,re.M|re.S):
        out+=eval(m[2])
    return out
rs=subprocess.run(['git','log','--first-parent','--reverse','--format=%h','origin/main~0..HEAD','--','portal-fe/scripts/diorama/parts.py'],capture_output=True,text=True).stdout.split()
p=('a83f48c44',mats('a83f48c44')); print(p[0],len(p[1]),len(set(p[1])))
for r in rs+['HEAD']:
    m=mats(r); k=next((i for i,(a,b) in enumerate(zip(p[1],m)) if a!=b),None); print(r,len(m),'appended only' if k is None and len(m)>=len(p[1]) else f'CHANGED from {k}: {p[1][k] if k is not None else ""} -> {m[k] if k is not None else ""}'); p=(r,m)
