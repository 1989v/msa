"""python mergestep.py <lane> [--from rev] [--to rev] [file.py:k=choice …] : bring what a lane committed since it was last merged here into the current branch, as a merge commit.
The base is the lane's own commit merged last time, so what lanes took from one another does not come back as a conflict.
Lists merge entry by entry, other sources line by line and then word by word. Undecided places are printed and nothing is written.
choice: o (ours) t (theirs) b (base) ot / to (both) or =text"""
import re,subprocess,sys,tempfile,os,json
lane=sys.argv[1]; ar=sys.argv[2:]; fr=ar[ar.index('--from')+1] if '--from' in ar else None; pick={}
for a in ar:
    m=re.match(r'([\w.\-]+):(\d+)=(.*)$',a,re.S)
    if m: pick[(m[1],int(m[2]))]=m[3]
g=lambda *a,ok=True:subprocess.run(['git',*a],capture_output=True,text=True)
top=g('rev-parse','--show-toplevel').stdout.strip(); os.chdir(top); tip=g('rev-parse',ar[ar.index('--to')+1] if '--to' in ar else f'lane/{lane}').stdout.strip()
base=fr or next((c for c in g('rev-list','--first-parent',f'lane/{lane}').stdout.split() if g('merge-base','--is-ancestor',c,'HEAD').returncode==0),None)
print(lane,'from',base[:9],'to',tip[:9]); NL='\u2424'; d=tempfile.mkdtemp()
def merge(o,b,t):
    P=[]
    for n,s in(('o',o),('b',b),('t',t)): q=f'{d}/{n}'; open(q,'w').write(s); P.append(q)
    r=subprocess.run(['git','merge-file','-p','--diff3','--marker-size=17',*P],capture_output=True,text=True).stdout; out=[]
    for p in re.split(r'(<{17} [^\n]*\n.*?>{17} [^\n]*\n)',r,flags=re.S):
        m=re.match(r'<{17} [^\n]*\n(.*?)\|{17} [^\n]*\n(.*?)={17}\n(.*?)>{17} ',p,re.S); out.append(m.groups() if m else p)
    return out
enc=lambda s:'\n'.join(t.replace('\n',NL) for t in re.findall(r'\w+|\n|[^\w]',s))+'\n'; dec=lambda s:s.replace('\n','').replace(NL,'\n')
show=lambda r,f:(lambda x:x.stdout if x.returncode==0 else None)(g('show',f'{r}:{f}'))
def entries(o,b,t,key):
    B,O,T=({e[key]:e for e in json.loads(x)} for x in(b,o,t)); out=[]
    for k in list(O)+[k for k in T if k not in O]:
        x,y,z=B.get(k),O.get(k),T.get(k)
        if x is not None and (y is None or z is None): continue
        if y is None: out.append(z)
        elif z is None or z==x or y==z: out.append(y)
        elif y==x: out.append(z)
        else: sys.exit(f'both sides changed the entry {k}')
    return json.dumps(out,ensure_ascii=False,indent=1)+'\n'*o.endswith('\n') if o.startswith('[\n {\n') else '[\n'+',\n'.join(' '*(1 if o.startswith('[\n ') else 0)+json.dumps(e,ensure_ascii=False) for e in out)+'\n]\n'
new={}; gone=[]; left=0; binary={l.split('\t')[2] for l in g('diff','--no-renames','--numstat',base,tip).stdout.split('\n') if l.startswith('-\t')}; raw=[]; blob=lambda r,f:g('rev-parse','-q','--verify',f'{r}:{f}').stdout.strip()
for f in g('diff','--name-only',base,tip).stdout.split('\n'):
    if not f or f.endswith(('packs.json','hours.json')) or '/dioramas/packs/' in f: continue
    if f in binary:
        o,b,t=blob('HEAD',f),blob(base,f),blob(tip,f)
        if t and t!=o: raw.append(f) if o in('',b) else sys.exit(f'both sides changed the binary file {f}')
        elif not t: gone.append(f)
        continue
    o,b,t=show('HEAD',f),show(base,f),show(tip,f)
    if t==o: continue
    if t is None: gone.append(f); continue
    if o is None or o==b: new[f]=t; continue
    n=os.path.basename(f)
    if n in('heritage.json','landmarks.json'): new[f]=entries(o,b or '[]',t,'name' if n=='heritage.json' else 'id'); continue
    T=[]; out=[]; i=0
    for p in merge(o,b or '',t): T+=[p] if isinstance(p,str) else [dec(q) if isinstance(q,str) else tuple(dec(x) for x in q) for q in merge(*[enc(x) for x in p])]
    for j,p in enumerate(T):
        if isinstance(p,str): out.append(p); continue
        i+=1; c=pick.get((n,i))
        if c is None:
            left+=1; bf=''.join(x for x in T[max(0,j-3):j] if isinstance(x,str))[-200:]; af=''.join(x for x in T[j+1:j+4] if isinstance(x,str))[:160]
            print(f'── {n}:{i}\n before …{bf}\n OURS   [{p[0][:700]}]\n BASE   [{p[1][:700]}]\n THEIRS [{p[2][:700]}]\n after  {af}…')
        else: out.append({'o':p[0],'t':p[2],'b':p[1],'ot':p[0]+p[2],'to':p[2]+p[0]}.get(c,c[1:] if c.startswith('=') else None))
    new[f]=''.join(out)
if left: sys.exit(f'{left} places to decide; nothing written')
r=g('merge','-s','ours','--no-commit','--no-ff',tip); 
if r.returncode: sys.exit(r.stderr)
for f,s in new.items(): os.makedirs(os.path.dirname(f) or '.',exist_ok=True); open(f,'w').write(s); g('add','--',f)
for f in raw: g('checkout',tip,'--',f)
for f in gone: g('rm','-q','--',f)
print('changed',len(new),'removed',gone); r=g('commit','--no-edit','-m',f"Merge branch 'lane/{lane}' into {g('branch','--show-current').stdout.strip()}"); print(g('log','--oneline','-1').stdout.strip())
print('names lost in this merge:',flush=True); subprocess.run([sys.executable,os.path.join(os.path.dirname(os.path.abspath(__file__)),'lost.py')])
