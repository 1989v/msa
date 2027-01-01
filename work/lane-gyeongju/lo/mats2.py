import re
D='../../src/pages/place/tour3d/diorama/'
M=dict(theatrestone=(24,80.1,(174,155,131)),arenagreen=(24,80.15,(62,104,80)),arenared=(24,80.2,(184,78,74)),arenacoral=(24,80.25,(220,104,98)),terraceblue=(24,80.3,(108,152,184)),netteal=(24,80.35,(22,112,96)),arenaglass=(24,86,(34,44,50)),walkglass=(24,86.3,(92,104,102)),walkpaver=(24,80.4,(136,117,104)))
p=open('parts.py').read(); t=open(D+'palette.ts').read()
if 'theatrestone' not in p: assert not [k for k in M if re.search(r'\b'+k+r'\b',p+t)],'a name is taken'
if 'theatrestone' not in p:
    L=p.split('\n'); i=max(k for k,l in enumerate(L) if l.startswith('MATS+=')); L.insert(i+1,"MATS+=["+','.join(map(repr,M))+"]   # the indoor park beside the island: tan stone of the theatre, green roof, red frames and their coral wings, blue terrace, green netting, dark glass of the barrel roof drawn in panes"); open('parts.py','w').write('\n'.join(L))
t=open(D+'palette.ts').read(); L=[l for l in t.split('\n') if not re.match(r'\s*theatrestone:',l)]; at=[i for i,l in enumerate(L) if re.match(r'\s*cityasphalt',l)]; assert len(at)==3,at
f=[lambda v:str(v[0]),lambda v:str(v[1]),lambda v:'[%d, %d, %d]'%v[2]]
for j in(2,1,0): L.insert(at[j],'  '+', '.join(f'{k}: {f[j](v)}' for k,v in M.items())+',')   # before the line found: that one may close the table
open(D+'palette.ts','w').write('\n'.join(L))
k=open('pack.py').read()
if 'arenaglass' not in k: n="'fleckhip','patchshingle'}\n"; assert k.count(n)==1; k=k.replace(n,n+"METRIC|={'arenaglass'}\n",1); open('pack.py','w').write(k)
g=open(D+'surface.glsl.ts').read()
a="  if(kd==24&&vB.y>49.5){ // asphalt"; assert g.count(a)==1
g=g.replace('vB.y>79.5&&vB.y<85.5) return storybook(','vB.y>79.5&&vB.y<86.5) return storybook('); assert 'vB.y<86.5) return storybook(' in g
fn=open('~/.cache/msa-diorama/lane-gyeongju/lo/storybook.glsl').read().rstrip('\n')+'\n'
if 'vec3 storybook(' in g: s=g.index('vec3 storybook('); e=g.index('vec3 sailCloth('); g=g[:s]+fn+g[e:]
else: g=g.replace('vec3 sailCloth(',fn+'vec3 sailCloth(',1)
open(D+'surface.glsl.ts','w').write(g)
