"""git merge driver for the one-line-per-entry lists: python merge3.py <key> base ours theirs -> writes ours
keeps an entry only when neither side removed it; takes the side that changed it; stops when both changed it differently"""
import sys,json
key,B,O,T=sys.argv[1:5]; rd=lambda p:json.load(open(p)); b,o,t=({e[key]:e for e in rd(p)} for p in(B,O,T)); out=[]; bad=[]
for k in list(o)+[k for k in t if k not in o]:
    x,y,z=b.get(k),o.get(k),t.get(k)
    if x is not None and (y is None or z is None): continue
    if y is None: out.append(z)
    elif z is None or z==x or y==z: out.append(y)
    elif y==x: out.append(z)
    else: bad.append(k)
if bad: print('both sides changed',bad,file=sys.stderr); sys.exit(1)
raw=open(O).read(); open(O,'w').write(json.dumps(out,ensure_ascii=False,indent=1)+'\n'*raw.endswith('\n') if raw.startswith('[\n {\n') else '[\n'+',\n'.join(' '*(1 if raw.startswith('[\n ') else 0)+json.dumps(e,ensure_ascii=False) for e in out)+'\n]\n')
