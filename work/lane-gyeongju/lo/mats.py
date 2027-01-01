import re
D='../../src/pages/place/tour3d/diorama/'
M=dict(castlelime=(24,80,(216,208,194)),pinkashlar=(24,81,(200,180,166)),motleybrick=(24,82,(214,188,172)),fleckshingle=(24,83,(104,136,168)),fleckhip=(24,83.5,(96,144,192)),patchshingle=(24,84,(70,140,200)),taupetimber=(24,85,(128,115,106)))
p=open('parts.py').read(); t=open(D+'palette.ts').read()
if 'castlelime' not in p: assert not [k for k in M if re.search(r'\b'+k+r'\b',p+t)],'a name is taken'
if 'castlelime' not in p:
    L=p.split('\n'); i=max(k for k,l in enumerate(L) if l.startswith('MATS+=')); L.insert(i+1,"MATS+=["+','.join(map(repr,M))+"]   # a storybook castle: lime-washed render, sawn pinkish stone, a chimney of many-coloured bricks, pale blue shingles with white flecks, shingles of mixed blues, taupe timber"); open('parts.py','w').write('\n'.join(L))
t=open(D+'palette.ts').read(); L=[l for l in t.split('\n') if not re.match(r'\s*castlelime:',l)]; at=[i for i,l in enumerate(L) if re.match(r'\s*cityasphalt',l)]; assert len(at)==3,at
f=[lambda v:str(v[0]),lambda v:str(v[1]),lambda v:'[%d, %d, %d]'%v[2]]
for j in(2,1,0): L.insert(at[j],'  '+', '.join(f'{k}: {f[j](v)}' for k,v in M.items())+',')   # before the line found: that one may close the table
open(D+'palette.ts','w').write('\n'.join(L))
k=open('pack.py').read()
if 'pinkashlar' not in k: k=k.replace("METRIC|={'nightsail'}\n","METRIC|={'nightsail'}\nMETRIC|={'pinkashlar','motleybrick','fleckshingle','fleckhip','patchshingle'}\n",1); open('pack.py','w').write(k)
g=open(D+'surface.glsl.ts').read()
a="  if(kd==24&&vB.y>49.5){ // asphalt"; assert g.count(a)==1
if 'return storybook(' not in g: g=g.replace(a,"  if(kd==24&&vB.y>79.5&&vB.y<85.5) return storybook(c,N,vQ,n0,n1,n2,st,r);\n"+a)
fn=open('~/.cache/msa-diorama/lane-gyeongju/lo/storybook.glsl').read().rstrip('\n')+'\n'
if 'vec3 storybook(' in g: s=g.index('vec3 storybook('); e=g.index('vec3 sailCloth('); g=g[:s]+fn+g[e:]
else: g=g.replace('vec3 sailCloth(',fn+'vec3 sailCloth(',1)
open(D+'surface.glsl.ts','w').write(g)
