import os
S=os.path.expanduser('~/.cache/msa-diorama/lane-gyeongju')
def ed(p,R):
    s=open(p).read()
    for a,b in R: assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,'w').write(s)
D='../../src/pages/place/tour3d/diorama/'
ed(D+'surface.glsl.ts',[("if(near>.5&&hole>.5) discard; c*=mix(.56,1.,near); }","if(near>.5&&hole>.5) discard; c*=mix(.56,1.,near); if(abs(vQ.x)+abs(vQ.y)<1e-4){ gRough=.6; gMetal=c*.10; return c*.40; } }"),("lit=vB.y>4.5?.85:.30;","lit=vB.y>4.5?1.3:.30;")])
s=open(S+'/mg/sw_site.py').read()
for a,b in [("],.12),([(1165","],.30),([(1165"),("(1215,790)],.12)","(1215,790)],.30)"),("(1255,710)],.14)","(1255,710)],.32)"),("(1285,650)],.16)","(1285,650)],.34)"),("(1325,500)],.16)","(1325,500)],.32)")]: assert s.count(a)==1,a; s=s.replace(a,b)
open(S+'/mg/sw_site.py','w').write(s)
