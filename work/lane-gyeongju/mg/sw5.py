def ed(p,R):
    s=open(p).read()
    for a,b in R: assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,'w').write(s)
D='../../src/pages/place/tour3d/diorama/'
ed(D+'palette.ts',[("stepgrate: 5, greypaver: 2,","stepgrate: 5, greypaver: 3,")])
ed(D+'surface.glsl.ts',[("lamp=vec3(.40,.42,.46); } amb+=","lamp=vec3(.40,.42,.46); } if(kq==17&&vB.y>2.5){ lit=.28; lamp=vec3(.42,.42,.42); } amb+=")])
ed('sights.py',[
 ("[v[[0,3,2,1]][:,1:],v[:,1:]],I['steel'],.5)","[[(0,0)]*4]*2,I['stepgrate'],.5)"),
 ("[v[:,[0,2]],v[::-1][:,[0,2]]],I['steel'],.5)","[[(0,0)]*4]*2,I['stepgrate'],.5)"),
 ("box(g,(x,y,z+.02),(1.3,1.3,.66),.03,I['concrete'])","b=M(); box(b,(x,y,z+.02),(1.3,1.3,.66),.03,I['greypaver'],.5); b.uv=[np.full((len(u),2),(.15,.04)) for u in b.uv]; g.merge(b)")])
