import os
R=os.path.expanduser('~/IdeaProjects/msa-diorama-jeju/portal-fe/')
def sub(f,*prs):
    s=open(R+f).read()
    for a,b in prs: assert s.count(a)==1,(f,s.count(a),a[:90]); s=s.replace(a,b)
    open(R+f,'w').write(s)
sub('scripts/diorama/land.py',("m=(np.maximum(np.abs(a),np.abs(b))>R+2)&(cover.at('tree',a,b)>.6); w=np.nonzero(m)[0][:int(cap*.35) if rim is None else rim]","m=(np.maximum(np.abs(a),np.abs(b))>R+2)&(cover.at('tree',a,b)>.6); bald=rim if isinstance(rim,list) else []; m&=np.all([np.hypot(a-x_,b-y_)>r_ for x_,y_,r_ in bald],0) if bald else True; w=np.nonzero(m)[0][:int(cap*.35) if rim is None or bald else rim]"),
 ("Returns x, y, z, scale, kind, surveyed\"\"\"","`rim`: how many trees stand past the square, or circles there that stay bare. Returns x, y, z, scale, kind, surveyed\"\"\""))
sub('src/pages/place/tour3d/diorama/surface.glsl.ts',
 ("L(vec3(150.,96.,58.))*tone*(1.-be)","L(vec3(136.,100.,74.))*tone*(1.-be)"),
 ("t*=R01(a.x*.50+b.y*.50+(t-.5)*.16,.40,.58); return mix(c,mix(L(vec3(20.,84.,82.)),L(vec3(48.,118.,102.)),R01(b.z,.45,.7)),t); }","t*=R01(a.x*.60+b.y*.40+(t-.5)*.20,.38,.62); return mix(c,mix(L(vec3(14.,62.,70.)),L(vec3(30.,86.,82.)),R01(a.w*.6+b.z*.4,.40,.66)),t); }"))
sub('src/pages/place/tour3d/diorama/drawn.ts',("h - 0.12 + 0.27 * noise(line[i], 1)","h - 0.1 + 0.22 * noise(line[i], 1)"),("(noise(line[i], 5) - 0.5) * 0.22","(noise(line[i], 5) - 0.5) * 0.11"))
p=os.path.expanduser('~/.cache/msa-diorama/lane-jeju/gen_ud.py'); s=open(p).read()
def one(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
one("low=True,pine=.6,","low=True,pine=.6,rim=[[0,-560,130],[150,-560,110]],")
# the coast that stands seaward of the smoothed cliff line is rock too, not sand
one("sed=0","sed=0") if False else None
open(p,'w').write(s)
