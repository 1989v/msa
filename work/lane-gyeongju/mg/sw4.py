import os
S=os.path.expanduser('~/.cache/msa-diorama/lane-gyeongju')
def ed(p,R):
    s=open(p).read()
    for a,b in R: assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,'w').write(s)
D='../../src/pages/place/tour3d/diorama/'
ed(D+'surface.glsl.ts',[("amb+=uNight*lit*vec3(.50,.31,.145)*(e.y+.05); }","vec3 lamp=vec3(.50,.31,.145); if(kq==24&&vB.y>2.5){ lit=vB.y>4.5?.85:.30; lamp=vec3(.40,.42,.46); } amb+=uNight*lit*lamp*(e.y+.05); }   // steel lit by the white line along its rail"),
 ("reflectedLight.indirectDiffuse+=uNight*vec3(1.5,1.6,1.75);","reflectedLight.indirectDiffuse+=uNight*vec3(2.2,2.35,2.6);")])
ed('sights.py',[("V,B,.015,4,'ledline')","V,B,.024,4,'ledline')"),("c=np.gradient(C,axis=0); face(g,g_,'granite',","c=np.gradient(C,axis=0); face(g,g_,'greypaver',")])
s=open('sights.py').read(); i=s.index('    for q,h in seats:'); j=s.index('    if mound:',i); f=s[i:j]; print(f.count("'granite'")); f=f.replace("'granite'","'greypaver'"); open('sights.py','w').write(s[:i]+f+s[j:])
ed(S+'/mg/sw_site.py',[("int(p.area/15)","int(p.area/10)")])
