import os,re
p='gwangjang.py'; s=open(p).read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
sub("bx(m,(0,0,0),(.26,.02,.80),'signyellow',W); flat(m,W,('칼국수','수제비','비빔밥','빈대떡','떡볶이','모듬전')[v%6],0,0,.20,'signblack',y=-.014,t=.15,up=True,pitch=1.15)",
    "bx(m,(0,0,0),(.26,.02,.80),'signyellow',W); [flat(m,X,('칼국수','수제비','비빔밥','빈대떡','떡볶이','모듬전')[v%6],0,0,.20,'signblack',y=-.014,t=.15,up=True,pitch=1.15) for X in(W,W@T(rz=np.pi))]")
i=s.index("        for s,t in((-1,FOOD[(v*3)%16])"); j=s.index("\n",i); a=s[i:j]; b=a.replace("flat(m,W,t,0,0,min(.30,1.1/len(t)),ink,y=-.02,t=.14)","[flat(m,X,t,0,0,min(.30,1.1/len(t)),ink,y=-.02,t=.14) for X in(W,W@T(rz=np.pi))]"); assert a!=b; s=s[:i]+b+s[j:]
open(p,'w').write(s)
p=os.environ['LANE_ROOT']+'/portal-fe/src/pages/place/tour3d/diorama/palette.ts'; t=open(p).read(); a="gatebrown: [74, 54, 44]"; assert t.count(a)==1; open(p,'w').write(t.replace(a,"gatebrown: [70, 57, 49]"))
p=os.environ['LANE_ROOT']+'/portal-fe/src/pages/place/tour3d/diorama/surface.glsl.ts'; t=open(p).read(); a="c=mix(even,c,.5);"; assert t.count(a)==1; open(p,'w').write(t.replace(a,"c=mix(even*.94,c,.34);"))
