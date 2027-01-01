import os
def sub(f,*R):
    s=open(f).read()
    for a,b in R: assert s.count(a)==1,(f,a[:90],s.count(a)); s=s.replace(a,b)
    open(f,'w').write(s)
sub('sights.py',("def outline(a,b):\n    \"\"\"rings round the ground between two lines that run side by side, also where one of them loops over itself\"\"\"","def outline(a,b,least=2000):\n    \"\"\"rings round the ground between two lines that run side by side, also where one of them loops over itself. least: open patches between them smaller than this count as covered\"\"\""),
 ("if Polygon(h).area>2000])]","if Polygon(h).area>least])]"),
 ("rings=outline(f[:,:2],l[:,:2]),foot=f,**(","rings=outline(f[:,:2],l[:,:2],*(() if arch is None else (4,))),foot=f,**("))
