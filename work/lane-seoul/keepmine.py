# keepmine.py <id prefix>…  : landmarks.json keeps HEAD's text for every line whose id does not start with one of the prefixes
import subprocess,sys,re,json
P='portal-fe/scripts/diorama/landmarks.json'; R='~/IdeaProjects/msa-diorama-seoul/'; pre=tuple(sys.argv[1:])
def split(t):  # entry id -> text block
    B=[];cur=[]
    for l in t.split('\n'):
        if l.startswith('{"id"') and cur: B.append('\n'.join(cur)); cur=[]
        cur.append(l)
    B.append('\n'.join(cur)); return B
idof=lambda b:(re.search(r'\{"id": "([^"]+)"',b) or [None,None])[1]
new=open(R+P).read(); old=subprocess.check_output(['git','-C',R,'show','HEAD:'+P]).decode()
O={idof(b):b for b in split(old)}; out=[]; n=0
for b in split(new):
    i=idof(b)
    if i and not i.startswith(pre) and i in O:
        o=O[i]; body=lambda s:s.rstrip().rstrip(']').rstrip().rstrip(','); tail=b[len(body(b)):]; nb=body(o)+tail; n+=nb!=b; b=nb
    out.append(b)
t='\n'.join(out); json.loads(t); open(R+P,'w').write(t); print('kept',n)
