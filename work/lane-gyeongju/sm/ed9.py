import os
D='../../src/pages/place/tour3d/diorama/'
def edit(f,E):
    s=open(f).read()
    for a,b,*n in E: n=n[0] if n else 1; assert s.count(a)==n,(f,s.count(a),a[:90]); s=s.replace(a,b)
    open(f,'w').write(s)
edit(D+'surface.glsl.ts',[("vec3(.97,.90,1.04)), n=","vec3(.93,.95,.97)), n="),("c=mix(c,c*.52,seam","c=mix(c,c*.64,seam"),("mix(vec3(.052,.0155,.104),vec3(.015,.0095,.046),","mix(vec3(.040,.0095,.080),vec3(.0085,.0042,.028),")])
edit('seomun.py',[("fine,r,range(len(q)),low=3.4)","fine,r,range(len(q)),low=3.4,under=7.6)"),("t=(2,1,0,2)","t=(2,0,2,2)")])
edit(os.environ['S']+'/sm/all.sh',[("long=27,93.6,7.0,-20,90.6,1.2","long=21.5,93.7,6.7,-20,90.8,1.2")])
