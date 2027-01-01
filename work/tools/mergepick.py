"""python mergepick.py <file in conflict> [k=choice …] : merge line by line, then word by word inside the lines both sides changed.
Without choices it shows what is left. choice: o (ours) t (theirs) b (base) ot / to (both, in that order) or =text"""
import re,subprocess,sys,tempfile
f=sys.argv[1]; pick=dict(a.split('=',1) for a in sys.argv[2:]); NL='\u2424'; d=tempfile.mkdtemp()
top=subprocess.run(['git','rev-parse','--show-toplevel'],capture_output=True,text=True).stdout.strip()
def merge(o,b,t,style='--diff3'):
    P=[]
    for n,s in(('o',o),('b',b),('t',t)): q=f'{d}/{n}'; open(q,'w').write(s); P.append(q)
    r=subprocess.run(['git','merge-file','-p',style,*P],capture_output=True,text=True).stdout; out=[]
    for p in re.split(r'(<<<<<<< [^\n]*\n.*?>>>>>>> [^\n]*\n)',r,flags=re.S):
        m=re.match(r'<<<<<<< [^\n]*\n(.*?)\|\|\|\|\|\|\| [^\n]*\n(.*?)=======\n(.*?)>>>>>>> ',p,re.S); out.append(m.groups() if m else p)
    return out
enc=lambda s:'\n'.join(t.replace('\n',NL) for t in re.findall(r'\w+|\n|[^\w]',s))+'\n'
dec=lambda s:s.replace('\n','').replace(NL,'\n')
S=[subprocess.run(['git','-C',top,'show',f':{k}:{f}'],capture_output=True,text=True).stdout for k in(2,1,3)]; T=[]
for p in merge(*S):
    if isinstance(p,str): T.append(p); continue
    T+=[dec(q) if isinstance(q,str) else tuple(dec(x) for x in q) for q in merge(*[enc(x) for x in p])]
out=[]; i=left=0
for j,p in enumerate(T):
    if isinstance(p,str): out.append(p); continue
    i+=1; o,b,t=p; c=pick.get(str(i))
    if c is None:
        left+=1; bf=''.join(x for x in T[max(0,j-3):j] if isinstance(x,str))[-200:]; af=''.join(x for x in T[j+1:j+4] if isinstance(x,str))[:160]
        print(f'── {i}\n before …{bf}\n OURS   [{o[:900]}]\n BASE   [{b[:900]}]\n THEIRS [{t[:900]}]\n after  {af}…')
    else: out.append({'o':o,'t':t,'b':b,'ot':o+t,'to':t+o}.get(c,c[1:] if c.startswith('=') else None))
if left: sys.exit(f'{left} conflicts to decide')
open(f'{top}/{f}','w').write(''.join(out)); print('written',f,i,'choices')
