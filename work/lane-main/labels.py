import json,re,subprocess,glob,os,sys
sys.path.insert(0,'scripts/diorama')
src=''.join(open(f).read() for f in glob.glob('scripts/diorama/*.py')); L=json.load(open('src/pages/place/tour3d/diorama/parts.json'))
K=set(re.findall(r"pt\('([a-z0-9]+)'",''.join(open('scripts/diorama/'+f).read() for f in('steelmuseum.py','tilemuseum.py'))))
print([k for k in sorted(K) if k not in L])
