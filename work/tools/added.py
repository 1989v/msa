"""python added.py <lane>=<site>,<site> ... : bytes of pack files the main checkout does not have yet, per site and together (files shared by sites count once)"""
import sys,os,json,re,brotli,struct
H=os.path.expanduser('~/IdeaProjects/'); P='/portal-fe/public/dioramas/packs/'; J='/portal-fe/src/pages/place/tour3d/diorama/packs.json'; have=set(os.listdir(H+'msa-diorama'+P)); seen=set(); total=0
for a in sys.argv[1:]:
    lane,sites=a.split('='); R=H+'msa-diorama-'+lane; M=json.load(open(R+J))
    for s in sites.split(','):
        f=M[s]; raw=brotli.decompress(open(R+P+f,'rb').read()); names={f}|set(m.decode() for m in re.findall(rb'(?:hall|ground)-[A-Za-z0-9-]+\.[0-9a-f]{6,}\.[a-z.]+',raw)); new={n for n in names-have-seen if os.path.exists(R+P+n)}; b=sum(os.path.getsize(R+P+n) for n in new); seen|=new; total+=b; print(f'{lane:12} {s:14} files {len(names):4} new {len(new):4} {b/2**20:6.1f} MiB')
print(f'together {total/2**20:.1f} MiB')
