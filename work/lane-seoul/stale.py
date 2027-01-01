# stale.py [ref]: places whose near models were packed with another order of materials than the list in their base file
import subprocess,re,json,sys,os,functools,tempfile
R='~/IdeaProjects/msa-diorama-seoul'; ref=sys.argv[1] if len(sys.argv)>1 else 'lane/all'; P='portal-fe/public/dioramas/packs/'
git=lambda *a:subprocess.check_output(['git','-C',R,*a])
@functools.lru_cache(None)
def mats(c):
    t=git('show',c+':portal-fe/scripts/diorama/parts.py').decode(); L=[]
    for m in re.finditer(r"^MATS\s*\+?=\s*(\[.*?\])",t,re.M|re.S): L+=eval(m.group(1))
    return L
last={}; cur=None
for l in git('log','--format=@%h','--name-only',ref,'-n','400','--',P).decode().split('\n'):
    if l.startswith('@'): cur=l[1:]
    elif l: last.setdefault(l.split('/')[-1],cur)
files=[f.split('/')[-1] for f in git('ls-tree','-r','--name-only',ref,P).decode().split()]
js="const z=require('zlib');let d=[];process.stdin.on('data',c=>d.push(c)).on('end',()=>{let b=Buffer.concat(d);for(const f of [z.brotliDecompressSync,z.gunzipSync,z.inflateSync]){try{b=f(b);break}catch{}}const n=b.readUInt32LE(4);process.stdout.write(b.subarray(8,8+n).toString('utf8').replace(/\\0+$/,''))})"
halls={f.split('.')[0][5:]:f for f in files if f.startswith('hall-')}
bad={}
for f in files:
    if not f.startswith('base-'): continue
    h=subprocess.run(['node','-e',js],input=git('show',f'{ref}:{P}{f}'),capture_output=True).stdout.decode()
    try: H=json.JSONDecoder().raw_decode(h)[0]
    except Exception as e: print('unread',f,h[:80]); continue
    M=H.get('mats') or []
    for n in H.get('nodes',[]):
        k=n.get('hall') or n.get('file') or n.get('id')
        if k not in halls: continue
        c=last.get(halls[k]); m=mats(c); d=next((i for i,(a,b) in enumerate(zip(M,m)) if a!=b),None)
        if d is not None: bad.setdefault(H['id'],[]).append((k,d,c))
for s,v in sorted(bad.items()): print(s,len(v),'halls, first difference at',min(x[1] for x in v),'| base',last.get(next(f for f in files if f.startswith('base-'+s+'.'))),'| hall commits',sorted({x[2] for x in v}))
print('places',len(bad))
