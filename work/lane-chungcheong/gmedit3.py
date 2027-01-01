import os,re
p='gwangjang.py'; s=open(p).read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
s=s.replace("'polishsteel'","'stallsteel'")
sub("('packgreen','liverbrown','packyellow','herbgreen','packred')[(v+n)%5]","('packgreen','gatebrown','packyellow','packgreen','packred')[(v+n)%5]")
sub("'ricewhite','kraftboard','liverbrown')\ndef shelfrow","'ricewhite','kraftboard','packcream')\ndef shelfrow")
sub("'packred','packblue','liverbrown')","'packred','packblue','gatebrown')")
sub("(-.36,'liverbrown'),(.3,'ricewhite')","(-.36,'gatebrown'),(.3,'ricewhite')")
sub("n=48 if fine else 16; t=np.linspace(0,2*np.pi,n+1); rg=","n=72 if fine else 16; t=np.linspace(0,2*np.pi,n+1); rg=")
sub("nb=48 if fine else 16","nb=72 if fine else 16")
sub("np.linspace(0,1,9) if fine","np.linspace(0,1,12) if fine")
sub("rg(R+.3,h+.9),rg(R+.3,z0+.52)","rg(R+.36,h+.9),rg(R+.27,z0+.52)")
sub("for p in rg(R+.24,0.)[:-1]]","for p in rg(R+.20,0.)[:-1:3]]")
open(p,'w').write(s)
p=os.environ['LANE_ROOT']+'/portal-fe/src/pages/place/tour3d/diorama/palette.ts'; t=open(p).read()
for n,c in dict(friedgold=[184,144,106],friedbrown=[148,114,92],signyellow=[204,170,106]).items(): t,k=re.subn(r'\b'+n+r': \[[^\]]*\]',f"{n}: [{', '.join(map(str,c))}]",t); assert k==1
open(p,'w').write(t)
