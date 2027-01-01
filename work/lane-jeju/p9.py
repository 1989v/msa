import os
def sub(f,*R):
    s=open(f).read()
    for a,b in R: assert s.count(a)==1,(f,a[:90],s.count(a)); s=s.replace(a,b)
    open(f,'w').write(s)
sub(os.path.expandvars('$S/gen_ud.py'),
 ("fo=gaussian_filter1d(fo,4)\n","fo=gaussian_filter1d(fo,4); FL=LineString(f)\nfor i_ in range(len(f)):   # a narrow neck leaves room for the other shore\n    while fo[i_]>5 and FL.distance(Point(f[i_]+n[i_]*(fo[i_]+9)))<.97*(fo[i_]+9): fo[i_]-=.5\nfo=gaussian_filter1d(np.min([np.roll(fo,q_) for q_ in range(-3,4)],0),3)\n"))
