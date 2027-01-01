import re
s=open('seomun.py').read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
sub("c=I['autopaint']; r=(k+.5)/8; kb=dict(rnd=r); F=lambda Q,f=False:grid(m,A_(Q,),c,smooth=True,rnd=r,flip=f)","c=I['autopaint']; r=(k+.5)/8; F=lambda Q:grid(m,A_(Q),c,smooth=True,rnd=r); pb=lambda at,size:box(m,at,size,0,c,r)\n    def bar(a,b,w,h): n=len(m.mat); beam(m,a,b,w,h,'cleanwhite'); m.mat[n:]=[c]*(len(m.mat)-n); m.rnd[n:]=[r]*(len(m.rnd)-n)")
sub("""        Q=[]
        for y,k_ in((-w,.90),(-w,1.),(w,1.),(w,.90)): pass
        X=A_(P)""","        X=A_(P)")
i=s.index("        bx(m,(-.05,0,.52),(4.5,.9,.16),'blackmetal')"); j=s.index("        [bx(m,(-2.31,s*.62,.68)")
s=s[:i]+"""        bx(m,(-.05,0,.52),(4.5,.9,.16),'blackmetal'); bx(m,(-.72,0,.80),(3.15,1.70,.07),'sheetgrey'); [pb((-.72,s*.84,1.02),(3.15,.05,.38)) for s in(-1,1)]; pb((-2.27,0,1.02),(.05,1.70,.38)); pb((.82,0,1.36),(.05,1.70,1.06))
"""+s[j:]
sub("n0=len(m.mat); beam(m,a,b,q*1.7,q*.9,'cleanwhite'); m.mat[n0:]=[c]*(len(m.mat)-n0); m.rnd[n0:]=[r]*(len(m.rnd)-n0)","bar(a,b,q*1.7,q*.9)")
sub("n0=len(m.mat); bx(m,(x3-.22,s*(w+.07),belt+.02),(.12,.20,.13),'cleanwhite'); m.mat[n0:]=[c]*(len(m.mat)-n0); m.rnd[n0:]=[r]*(len(m.rnd)-n0)","pb((x3-.22,s*(w+.07),belt+.02),(.12,.20,.13))")
sub(",'cleanwhite',T((0,0,0)),.9); bx(m,(-e*.955",",'cleanwhite',rnd=.9); bx(m,(-e*.955")
open('seomun.py','w').write(s)
