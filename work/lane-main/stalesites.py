"""which places show a material other than the one their models were baked with"""
import sys,os,json,pickle,subprocess,time,collections
sys.path[:0]=[os.environ['S'],os.getcwd()]
from matswhen import history
P='~/IdeaProjects/msa-diorama/portal-fe/public/dioramas/packs/'; W=os.environ['DIORAMA_WORK']; HI=history(); U=json.load(open(os.environ['S']+'/used.json'))
def at(t):
    m=HI[0][1]
    for a,b in HI:
        if a<=t: m=b
    return m
js="const z=require('zlib'),fs=require('fs');const o={};for(const f of fs.readdirSync(process.argv[1]))if(f.startsWith('base-')){const b=z.brotliDecompressSync(fs.readFileSync(process.argv[1]+f));const s=b.toString('latin1');const n=b.readUInt32LE(4);o[f]=[n,b.subarray(8,8+n).toString('utf8')]}process.stdout.write(JSON.stringify(o))"
raw=json.loads(subprocess.run(['node','-e',js,P],capture_output=True,text=True,check=True).stdout); bad=collections.defaultdict(list); n=0; sh=[]
for f,(k,h) in sorted(raw.items()):
    try: H=json.JSONDecoder().raw_decode(h)[0]
    except Exception as e: print('unread',f,k,repr(h[:120])); continue
    n+=1; M=H['mats']; s=H['id']; sp=pickle.load(open(f'{W}/{s}/site.pkl','rb')) if os.path.exists(f'{W}/{s}/site.pkl') else None
    if sp:
        x=[(u,sp['mats'][u],M[u] if u<len(M) else None) for u in U['site:'+s][1] if u>=len(M) or sp['mats'][u]!=M[u]]
        if x: bad[s].append(('FAR',x))
    for nd in H['nodes']:
        i=nd.get('hall') or nd.get('id')
        if i not in U: continue
        t,us=U[i]; L=at(t); x=[(u,L[u] if u<len(L) else None,M[u] if u<len(M) else None) for u in us if u>=len(L) or u>=len(M) or L[u]!=M[u]]
        if x: bad[s].append((i,time.strftime('%m-%d %H:%M',time.localtime(t)),x[:3]))
print('places read',n,'with a wrong material',len(bad))
for s,v in sorted(bad.items()): print(s,len(v),str(v[:2])[:330])
json.dump({k:[i[0] for i in v] for k,v in bad.items()},open(os.environ['S']+'/stale.json','w'))
