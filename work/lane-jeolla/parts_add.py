import json,re
p='../../src/pages/place/tour3d/diorama/parts.json'; raw=open(p).read(); d=json.loads(raw)
print(len(d), list(d.items())[-2:], repr(raw[:200]))
import subprocess
s=open('lakegarden.py').read(); ks=sorted(set(re.findall(r"pt\('(\w+)'",s))); print([k for k in ks if k not in d])
