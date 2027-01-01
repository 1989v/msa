import sys,os,json,pickle,subprocess,time
sys.path[:0]=[os.environ['S'],os.getcwd()]
from parts import MATS
P='~/IdeaProjects/msa-diorama/portal-fe/public/dioramas/packs/'; W=os.environ['DIORAMA_WORK']; U=json.load(open(os.environ['S']+'/used.json'))
js="const z=require('zlib'),fs=require('fs');const o={};for(const f of fs.readdirSync(process.argv[1]))if(f.startsWith('base-')){const b=z.brotliDecompressSync(fs.readFileSync(process.argv[1]+f));const n=b.readUInt32LE(4);o[f]=b.subarray(8,8+n).toString('utf8')}process.stdout.write(JSON.stringify(o))"
raw=json.loads(subprocess.run(['node','-e',js,P],capture_output=True,text=True,check=True).stdout)
pre=lambda a:list(a)==MATS[:len(a)]; near=set(); rows=[]
for f,h in sorted(raw.items()):
    H=json.JSONDecoder().raw_decode(h)[0]; s=H['id']; q=f'{W}/{s}/site.pkl'; M=H['mats']; sm=pickle.load(open(q,'rb'))['mats'] if os.path.exists(q) else None
    a=not pre(M); b=sm is not None and not pre(sm); hi=[n['id'] for n in H['nodes'] if any(u>=415 for u in U.get(n['id'],[0,[]])[1])]
    if a or b: rows.append(s); print(s,'base list',len(M),'other order' if a else 'ok','| baked list',len(sm) if sm else None,'other order' if b else 'ok','| models with moved numbers',len(hi),'of',len(H['nodes'])); near|=set(hi)
print('places',len(rows)); json.dump(rows,open(os.environ['S']+'/atrisk.json','w'))
