# resolve the merge: their lines first, the market's own lines after them; no violet light at night
import re
D='../../src/pages/place/tour3d/diorama/'
def blocks(f,fn):
    s=open(f).read(); n=0
    def r(m): nonlocal n; n+=1; return fn(n,m[1],m[2])
    s=re.sub(r'<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> lane/all\n',r,s,flags=re.S); assert '<<<<<<<' not in s and '>>>>>>>' not in s; open(f,'w').write(s); print(f.split('/')[-1],n)
blocks('pack.py',lambda n,a,b:b)
def parts(n,a,b): assert "'nightsail'," in a and "'nightlamp'," in a; return b+a.replace("'nightsail',","").replace("'nightlamp',","").replace("car paint and lanterns, their colours taken from the shade of the piece","car paint, its colour taken from the shade of the piece")
blocks('parts.py',parts)
def pal(n,a,b):
    arc=[l for l in a.split('\n') if l.strip().startswith('arcfloor')]; assert len(arc)==1; l=re.sub(r' (nightsail|nightlamp): (\[[^\]]*\]|[\d.]+),','',arc[0]); assert 'night' not in l; return b+l+'\n'
blocks(D+'palette.ts',pal)
def gl(n,a,b):
    if n==1: return b
    L=a.split('\n'); i=[k for k,l in enumerate(L) if 'under white sails the whole roof' in l][0]; m=L[i:i+4]; assert 'autopaint' not in ''.join(m) and 'vB.y<46.5' in m[3]
    m[0]=" if(kq==24&&vB.y>41.5&&vB.y<45.5){ // under white sails the whole roof gives light"
    x=" if(vB.y>45.2&&gN.z<0.) n=mix(vec3(.040,.0095,.080),vec3(.0085,.0042,.028),smoothstep(.1,3.4,vQ.y));"; assert x in m[1]; m[1]=m[1].replace(x,""); return b+'\n'.join(m)+'\n'
blocks(D+'surface.glsl.ts',gl)
g=open(D+'surface.glsl.ts').read(); x="  if(vB.y>46.5) return r<.5?c:L(vec3(104.,38.,98.));\n"; assert g.count(x)==1; open(D+'surface.glsl.ts','w').write(g.replace(x,""))
s=open('seomun.py').read()
for a,b,n in(("'nightsail'","'arcsail'",2),("6,I['nightlamp'],c=Q[-1],rnd=.2 if i%2 else .8)","6,I['maroon' if i%2 else 'purple'],c=Q[-1])",1)): assert s.count(a)==n,(a,s.count(a)); s=s.replace(a,b)
open('seomun.py','w').write(s)
